from mininet.node import OVSSwitch, RemoteController
from mininet.net import Mininet
from mininet.node import OVSSwitch, Controller
from mininet.cli import CLI
from mininet.log import setLogLevel

def create_topology():
    setLogLevel('info')
    
    net = Mininet(controller=lambda name: RemoteController(name, ip='127.0.0.1', port=6633), switch=OVSSwitch)
    
    print("*** Adding controller")
    
    print("*** Adding hosts")
    h1 = net.addHost('h1', ip='10.0.0.1')
    h2 = net.addHost('h2', ip='10.0.0.2')
    h3 = net.addHost('h3', ip='10.0.0.3')
    
    print("*** Adding Open vSwitch")
    s1 = net.addSwitch('s1', protocols='OpenFlow13')
    
    print("*** Creating links")
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(h3, s1)
    
    print("*** Starting network")
    net.start()
    
    print("*** Running pingall sanity check (Member 2 Requirement)")
    net.pingAll()
    
    print("*** Dropping into CLI for teammates to run Socket Apps")
    CLI(net)
    
    print("*** Stopping network")
    net.stop()

if __name__ == '__main__':
    create_topology()
    
