from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.topo import Topo
from mininet.log import setLogLevel
from mininet.cli import CLI

class BroadcastTopo(Topo):
    def build(self):
        # 2 switches
        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')

        # 4 hosts
        h1 = self.addHost('h1', ip='10.0.0.1/24')
        h2 = self.addHost('h2', ip='10.0.0.2/24')
        h3 = self.addHost('h3', ip='10.0.0.3/24')
        h4 = self.addHost('h4', ip='10.0.0.4/24')

        # Connect hosts to switches
        self.addLink(h1, s1)
        self.addLink(h2, s1)
        self.addLink(h3, s2)
        self.addLink(h4, s2)

        # Connect switches together
        self.addLink(s1, s2)

def run():
    topo = BroadcastTopo()
    net = Mininet(
        topo=topo,
        controller=RemoteController('c0', ip='127.0.0.1', port=6633),
        switch=OVSSwitch
    )
    net.start()
    print("=== Broadcast Control Topology Started ===")
    print("Hosts: h1=10.0.0.1, h2=10.0.0.2, h3=10.0.0.3, h4=10.0.0.4")
    print("Switches: s1 (h1,h2), s2 (h3,h4), s1-s2 linked")
    CLI(net)
    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    run()
