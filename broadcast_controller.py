from pox.core import core
from pox.lib.util import dpid_to_str
import pox.openflow.libopenflow_01 as of
from pox.lib.addresses import EthAddr
import time

log = core.getLogger()

BROADCAST_LIMIT = 10
TIME_WINDOW = 10

class BroadcastController(object):
    def __init__(self, connection):
        self.connection = connection
        self.mac_to_port = {}
        self.broadcast_count = 0
        self.window_start = time.time()
        connection.addListeners(self)
        log.info("Switch %s connected", dpid_to_str(connection.dpid))

    def _handle_PacketIn(self, event):
        packet = event.parsed
        if not packet.parsed:
            return

        dpid = event.connection.dpid
        in_port = event.port
        src = packet.src
        dst = packet.dst

        # Learn MAC
        self.mac_to_port[src] = in_port

        # Reset broadcast window
        now = time.time()
        if now - self.window_start > TIME_WINDOW:
            self.broadcast_count = 0
            self.window_start = now

        # Handle broadcast
        if dst == EthAddr("ff:ff:ff:ff:ff:ff"):
            self.broadcast_count += 1

            if self.broadcast_count > BROADCAST_LIMIT:
                # BLOCK - install drop rule
                log.warning("[BLOCKED] Excessive broadcast on switch %s count=%d",
                            dpid_to_str(dpid), self.broadcast_count)
                msg = of.ofp_flow_mod()
                msg.match.dl_dst = EthAddr("ff:ff:ff:ff:ff:ff")
                msg.priority = 100
                msg.idle_timeout = 10
                msg.hard_timeout = 30
                # No actions = drop
                event.connection.send(msg)
                return
            else:
                log.info("[ALLOWED] Broadcast on switch %s count=%d",
                         dpid_to_str(dpid), self.broadcast_count)
                # Flood
                msg = of.ofp_packet_out()
                msg.data = event.ofp
                msg.in_port = in_port
                msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
                event.connection.send(msg)
                return

        # Unicast - known destination
        if dst in self.mac_to_port:
            out_port = self.mac_to_port[dst]
            log.info("[LEARNED] %s -> port %s on switch %s", dst, out_port, dpid_to_str(dpid))

            # Install flow rule
            msg = of.ofp_flow_mod()
            msg.match.dl_dst = dst
            msg.match.in_port = in_port
            msg.idle_timeout = 30
            msg.priority = 50
            msg.actions.append(of.ofp_action_output(port=out_port))
            event.connection.send(msg)

            # Send this packet
            pout = of.ofp_packet_out()
            pout.data = event.ofp
            pout.in_port = in_port
            pout.actions.append(of.ofp_action_output(port=out_port))
            event.connection.send(pout)
        else:
            # Unknown - flood
            msg = of.ofp_packet_out()
            msg.data = event.ofp
            msg.in_port = in_port
            msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
            event.connection.send(msg)

def launch():
    def start_switch(event):
        BroadcastController(event.connection)
    core.openflow.addListenerByName("ConnectionUp", start_switch)
