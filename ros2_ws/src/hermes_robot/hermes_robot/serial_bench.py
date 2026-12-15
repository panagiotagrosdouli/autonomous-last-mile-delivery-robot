"""Read-only encoder telemetry adapter; cannot arm or command motors."""
import math,time
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

class SerialBench(Node):
    def __init__(self):
        super().__init__('serial_bench')
        import serial
        self.declare_parameter('port','');self.declare_parameter('ticks_per_rev',1024.)
        port=self.get_parameter('port').value;self.tpr=self.get_parameter('ticks_per_rev').value
        if not port or self.tpr<=0:raise ValueError('Specify serial port and encoder calibration')
        self.link=serial.Serial(port,115200,timeout=0,write_timeout=.1)
        self.link.write(b'STOP\n')
        self.buffer=bytearray();self.pub=self.create_publisher(JointState,'/hardware/encoder_states',10)
        self.prev=None;self.create_timer(.02,self.tick)
    def tick(self):
        self.buffer.extend(self.link.read(512))
        if len(self.buffer)>2048:self.buffer.clear();return
        while b'\n' in self.buffer:
            line,_,remaining=self.buffer.partition(b'\n');self.buffer=bytearray(remaining)
            try:
                tag,l,r=line.decode('ascii').split()
                if tag!='E':continue
                pos=[int(l)*2*math.pi/self.tpr,int(r)*2*math.pi/self.tpr]
            except (ValueError,UnicodeError):continue
            now=time.monotonic();msg=JointState();msg.header.stamp=self.get_clock().now().to_msg();msg.name=['left_joint','right_joint'];msg.position=pos
            if self.prev is not None and now>self.prev[0]+.005:
                msg.velocity=[(x-y)/(now-self.prev[0]) for x,y in zip(pos,self.prev[1])]
            self.prev=(now,pos);self.pub.publish(msg)
def main():
    rclpy.init();node=SerialBench()
    try:rclpy.spin(node)
    finally:
        try:node.link.write(b'STOP\n')
        finally:node.link.close();node.destroy_node();rclpy.shutdown()
