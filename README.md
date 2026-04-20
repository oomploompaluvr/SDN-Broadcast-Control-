# Broadcast Traffic Control using SDN (Mininet + POX)

## Problem Statement
Excessive broadcast traffic causes network congestion and degrades performance. This project implements an SDN-based solution using Mininet and the POX OpenFlow controller to detect and limit broadcast>

## Topology
- 2 OVS Switches: s1, s2
- 4 Hosts: h1=10.0.0.1, h2=10.0.0.2, h3=10.0.0.3, h4=10.0.0.4
- h1, h2 connected to s1 | h3, h4 connected to s2 | s1 linked to s2

## Setup
```bash
sudo apt install mininet
git clone https://github.com/noxrepo/pox.git
cp broadcast_controller.py ~/pox/pox/forwarding/
```

## System Architecture 
* Mininet creates a virtual network (hosts + switch)
* POX controller manages switch behavior
* Switch sends PacketIn events to controller
* Controller applies logic:
  - Allows ARP traffic
  - Detects broadcast packets
  - Counts packets per switch
  - Drops packets after threshold
  - Installs flow rules using OpenFlow

## Execution
Terminal 1:
```bash
cd ~/pox && python3 pox.py log.level --DEBUG forwarding.broadcast_controller
```
Terminal 2:
```bash
sudo python3 topology.py
```

## Test Scenarios
### Scenario 1 - Normal Unicast Traffic (Allowed)

```bash
Run in Mininet CLI:
mininet> pingall
```
*** Results: 0% dropped (12/12 received)
All 4 hosts can reach each other. Controller learns MAC addresses and installs flow rules.
------------------------------------------------------------------------------------------------------------------------------
### Scenario 2 - Broadcast Flood Attack (Blocked)
Run in Mininet CLI:
mininet> h1 ping -b -c 50 -i 0.01 10.0.0.255
50 packets transmitted, 0 received, 100% packet loss
Controller detects excessive broadcast at count=11 and installs drop rule. All subsequent broadcast packets are dropped at the switch level without reaching the controller.

## Performance Observations
- Latency: min=0.119ms, avg=10.832ms, max=51.986ms (h1 to h2, 5 pings)
- Throughput: 107 Gbits/sec (iperf, h1 to h3, 10 seconds)
- Flow rules installed automatically after first packet exchange
- Broadcast drop rule expires after 10 seconds (idle_timeout) allowing recovery

## Expected Output
- Normal traffic: 0% packet loss (pingall 12/12 received)
- Broadcast flood: 100% packet loss after controller blocks at count=11
- Flow rules installed with priority=50, idle_timeout=30s
- Drop rule installed with priority=100, idle_timeout=10s when flood detected

## Flow Table Evidence
After normal traffic:
priority=50, idle_timeout=30, in_port=s1-eth1, dl_dst=<mac>, actions=output:s1-eth2
priority=50, idle_timeout=30, in_port=s1-eth2, dl_dst=<mac>, actions=output:s1-eth1
After broadcast flood detected:
priority=100, idle_timeout=10, dl_dst=ff:ff:ff:ff:ff:ff, actions=drop

## Test Results
- Latency: avg 10.832ms (h1 to h2)
- Throughput: 107 Gbits/sec (iperf h1 to h3)
- Broadcast blocked at count=11, 50 packets dropped

## References
- Mininet: http://mininet.org
- POX Controller: https://github.com/noxrepo/pox
- OpenFlow 1.0: https://opennetworking.org
EOF# Broadcast Traffic Control using SDN (Mininet + POX)

https://docs.google.com/document/d/1biQ6o8b1YubErGnC369LW3GVYMju0oCMNWZwn9BH0I8/edit?tab=t.0

Name: Manasvi GV 
SRN: PES1UG24AM156

