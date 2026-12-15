"""Isolated simulation motion and safety integration test."""
import argparse, json, math, time
from pathlib import Path
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool
class Test(Node):
    def __init__(self):
        super().__init__('motion_safety_trial',parameter_overrides=[Parameter('use_sim_time',value=True)])
        self.pose=None;self.speed=None;self.command=None;self.scan=None
        self.pub=self.create_publisher(Twist,'/cmd_vel_requested',10)
        self.stop=self.create_publisher(Bool,'/estop',10)
        self.create_subscription(Twist,'/cmd_vel',self.cmd,10)
        self.create_subscription(Odometry,'/odom',self.odom,10)
        self.create_subscription(LaserScan,'/scan',lambda x:setattr(self,'scan',x),qos_profile_sensor_data)
    def cmd(self,msg):self.command=(msg.linear.x,msg.angular.z)
    def odom(self,msg):
        p=msg.pose.pose.position;self.pose=(p.x,p.y);self.speed=msg.twist.twist.linear.x
    def run_for(self,seconds,speed=None,stop=None):
        end=time.monotonic()+seconds
        while rclpy.ok() and time.monotonic()<end:
            if speed is not None:
                msg=Twist();msg.linear.x=speed;self.pub.publish(msg)
            if stop is not None:self.stop.publish(Bool(data=stop))
            rclpy.spin_once(self,timeout_sec=.05);time.sleep(.03)
    def halted(self):return self.command is not None and abs(self.command[0])+abs(self.command[1])<1e-5
def main():
    p=argparse.ArgumentParser();p.add_argument('--simulation-only',action='store_true',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    rclpy.init();n=Test();report={};failed=False
    try:
        n.run_for(4.)
        if n.pose is None or n.scan is None or n.get_clock().now().nanoseconds<=0:raise RuntimeError('No sim data')
        owners=[x.node_name for x in n.get_publishers_info_by_topic('/cmd_vel')]
        if owners!=['safety']:raise RuntimeError(f'Unexpected command publishers {owners}')
        start=n.pose;n.run_for(3.,.15)
        report['motion_distance_m']=math.dist(start,n.pose)
        report['motion_forwarded']=n.command is not None and n.command[0]>.05
        n.run_for(1.0)
        report['watchdog_zero']=n.halted()
        n.run_for(1.,.15,True)
        report['estop_zero']=n.halted()
        n.run_for(.4,.15)
        report['estop_latched']=n.halted()
        n.run_for(.5,0.,False)
        report['reset_zero']=n.halted()
        n.run_for(1.,.1)
        report['reset_accepts_new_command']=n.command is not None and n.command[0]>.05
        n.run_for(1.,0.)
        report['stationary_after_stop']=n.speed is not None and abs(n.speed)<.04
        if report['motion_distance_m']<.08 or not all(v for k,v in report.items() if k!='motion_distance_m'):raise RuntimeError('Motion/safety check failed')
    except Exception as exc:report['error']=str(exc);failed=True
    finally:
        n.run_for(.4,0.,True)
        path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
        n.destroy_node();rclpy.shutdown()
    if failed:raise SystemExit(1)
if __name__=='__main__':main()
