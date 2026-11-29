from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, DEAD_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ethernet, ipv4, udp
from ryu.lib import hub

THRESHOLD_MBPS = 25.0  # Dynamic mitigation threshold

class DynamicTrafficMonitor(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(DynamicTrafficMonitor, self).__init__(*args, **kwargs)
        self.mac_to_port = {}
        self.datapaths = {}
        self.prev_bytes = {}
        self.mitigated = set()
        self.monitor_thread = hub.spawn(self._monitor)

    @set_ev_cls(ofp_event.EventOFPStateChange, [MAIN_DISPATCHER, DEAD_DISPATCHER])
    def _state_change_handler(self, ev):
        dp = ev.datapath
        if ev.state == MAIN_DISPATCHER:
            self.datapaths[dp.id] = dp
        elif ev.state == DEAD_DISPATCHER:
            self.datapaths.pop(dp.id, None)

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        dp = ev.msg.datapath
        parser = dp.ofproto_parser
        # Default table-miss rule: send unknown packets to controller
        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(dp.ofproto.OFPP_CONTROLLER, dp.ofproto.OFPCML_NO_BUFFER)]
        self.add_flow(dp, 0, match, actions)
        self.logger.info("[RYU] Switch s%s connected. Table-miss flow installed.", dp.id)

    def add_flow(self, dp, priority, match, actions, idle_timeout=0):
        parser = dp.ofproto_parser
        inst = [parser.OFPInstructionActions(dp.ofproto.OFPIT_APPLY_ACTIONS, actions)]
        mod = parser.OFPFlowMod(datapath=dp, priority=priority, match=match,
                                instructions=inst, idle_timeout=idle_timeout)
        dp.send_msg(mod)

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def _packet_in_handler(self, ev):
        msg = ev.msg
        dp = msg.datapath
        ofp = dp.ofproto
        parser = dp.ofproto_parser
        in_port = msg.match['in_port']

        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocols(ethernet.ethernet)[0]
        dst, src = eth.dst, eth.src

        self.mac_to_port.setdefault(dp.id, {})
        self.mac_to_port[dp.id][src] = in_port
        out_port = self.mac_to_port[dp.id].get(dst, ofp.OFPP_FLOOD)
        actions = [parser.OFPActionOutput(out_port)]

        if out_port != ofp.OFPP_FLOOD:
            ip_pkt = pkt.get_protocol(ipv4.ipv4)
            udp_pkt = pkt.get_protocol(udp.udp)
            # Install explicit OpenFlow rule for UDP measurement traffic (port 5001)
            if ip_pkt and udp_pkt and udp_pkt.dst_port == 5001:
                match = parser.OFPMatch(eth_type=0x0800, ip_proto=17, udp_dst=5001, ipv4_dst=ip_pkt.dst)
                self.add_flow(dp, 10, match, actions, idle_timeout=30)
                self.logger.info("[RYU] Installed explicit UDP flow rule -> %s:5001", ip_pkt.dst)
            else:
                match = parser.OFPMatch(in_port=in_port, eth_dst=dst, eth_src=src)
                self.add_flow(dp, 1, match, actions, idle_timeout=30)

        out = parser.OFPPacketOut(datapath=dp, buffer_id=msg.buffer_id,
                                  in_port=in_port, actions=actions, data=msg.data)
        dp.send_msg(out)

    def _monitor(self):
        while True:
            for dp in list(self.datapaths.values()):
                req = dp.ofproto_parser.OFPFlowStatsRequest(dp)
                dp.send_msg(req)
            hub.sleep(1)  # Poll switch stats every 1 second

    @set_ev_cls(ofp_event.EventOFPFlowStatsReply, MAIN_DISPATCHER)
    def _flow_stats_reply_handler(self, ev):
        dp = ev.msg.datapath
        parser = dp.ofproto_parser
        for stat in ev.msg.body:
            if stat.priority == 10:  # Our explicit UDP measurement flow
                key = (dp.id, stat.match.get('ipv4_dst'))
                prev = self.prev_bytes.get(key, 0)
                delta_bytes = max(0, stat.byte_count - prev)
                self.prev_bytes[key] = stat.byte_count
                mbps = (delta_bytes * 8.0) / 1e6

                if mbps > 0:
                    self.logger.info("[RYU MONITOR] UDP Flow -> Pkts: %d | Live Rate: %.2f Mbps",
                                     stat.packet_count, mbps)

                # Dynamic reaction: drop excess traffic if rate exceeds threshold
                if mbps > THRESHOLD_MBPS and key not in self.mitigated:
                    self.mitigated.add(key)
                    match = parser.OFPMatch(eth_type=0x0800, ip_proto=17, udp_dst=5001)
                    self.add_flow(dp, 100, match, [], idle_timeout=5)  # Empty actions = DROP for 5s
                    self.logger.warning("[RYU ACTION] Threshold %.1f Mbps exceeded (%.2f Mbps)! "
                                        "Installed priority-100 DROP rule for 5s.", THRESHOLD_MBPS, mbps)
