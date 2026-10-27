from mininet.net import Mininet
from mininet.node import OVSSwitch, Controller
from mininet.log import setLogLevel
import time

def run_connectivity_test():
    setLogLevel('info')
    
    net = Mininet(controller=Controller, switch=OVSSwitch)
    net.addController('c0')
    
    h1 = net.addHost('h1', ip='10.0.0.1')
    h2 = net.addHost('h2', ip='10.0.0.2')
    h3 = net.addHost('h3', ip='10.0.0.3')
    s1 = net.addSwitch('s1')
    
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(h3, s1)
    
    net.start()
    
    print("\n*** Starting Automated Connectivity Sanity Check...")
    time.sleep(3) 
    
    drop_rate = net.pingAll()
    
    with open("connectivity_report.txt", "w") as log_file:
        log_file.write("--- Network Connectivity Sanity Check ---\n")
        log_file.write(f"Timestamp: {time.ctime()}\n")
        log_file.write(f"Packet Drop Rate: {drop_rate}%\n")
        
        if drop_rate == 0.0:
            log_file.write("Status: PASSED - Stable baseline achieved with zero packet loss.\n")
            print("\n*** SUCCESS: 0% packet loss. Network is ready for UDP testing.")
        else:
            log_file.write("Status: FAILED - Packet loss detected. Check topology and controller.\n")
            print(f"\n*** WARNING: {drop_rate}% packet loss detected. Baseline unstable.")
            
    print("*** Report saved to 'connectivity_report.txt'")
    
    net.stop()

if __name__ == '__main__':
    run_connectivity_test()
    
