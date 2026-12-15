"""Synthetic battery signal for mission tests, not measured energy consumption."""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import BatteryState
class Battery(Node):
    def __init__(self):
        super().__init__('simulation_battery')
        if not self.get_parameter('use_sim_time').value:raise RuntimeError('Simulation only')
        self.declare_parameter('percentage',.8)
        self.pub=self.create_publisher(BatteryState,'/battery_state',10)
        self.create_timer(.2,self.tick)
    def tick(self):
        msg=BatteryState();msg.header.stamp=self.get_clock().now().to_msg()
        msg.percentage=float(self.get_parameter('percentage').value)
        self.pub.publish(msg)
def main():
    rclpy.init();n=Battery()
    try:rclpy.spin(n)
    finally:n.destroy_node();rclpy.shutdown()
