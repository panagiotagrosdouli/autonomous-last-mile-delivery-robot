"""Controlled simulation-only trial with Nav2 and Gazebo contact instrumentation.
No physical hardware use. Collision counts come only from the Gazebo contact sensor.
"""
import argparse,json,math,time
from pathlib import Path
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav_msgs.msg import Odometry
from nav2_msgs.action import NavigateToPose
from sensor_msgs.msg import LaserScan
from ros_gz_interfaces.msg import Contacts
from std_msgs.msg import Bool
from action_msgs.msg import GoalStatus

class Trial(Node):
    def __init__(self):
        super().__init__('simulation_trial',parameter_overrides=[Parameter('use_sim_time',value=True)])
        self.last=None;self.distance=0.;self.clearance=math.inf
        self.collision_sensor_messages=0;self.collision_contact_samples=0
        self.collision_pairs=set()
        self.create_subscription(Odometry,'/odom',self.odom,10)
        self.create_subscription(LaserScan,'/scan',self.scan,qos_profile_sensor_data)
        self.create_subscription(Contacts,'/contacts',self.contacts,qos_profile_sensor_data)
        self.initial=self.create_publisher(PoseWithCovarianceStamped,'/initialpose',10)
        self.estop=self.create_publisher(Bool,'/estop',10)
        self.client=ActionClient(self,NavigateToPose,'navigate_to_pose')
    def odom(self,msg):
        p=msg.pose.pose.position;cur=(p.x,p.y)
        if self.last is not None:self.distance+=math.dist(cur,self.last)
        self.last=cur
    def scan(self,msg):
        values=[x for x in msg.ranges if math.isfinite(x) and msg.range_min<=x<=msg.range_max]
        if values:self.clearance=min(self.clearance,min(values))
    @staticmethod
    def _entity_name(entity):
        name=getattr(entity,'name',entity)
        return name if isinstance(name,str) else ''
    def contacts(self,msg):
        self.collision_sensor_messages+=1
        for contact in msg.contacts:
            first=self._entity_name(getattr(contact,'collision1',None))
            second=self._entity_name(getattr(contact,'collision2',None))
            pair=tuple(sorted(name for name in (first,second) if name))
            if pair:
                self.collision_pairs.add(pair)
            else:
                self.collision_contact_samples+=1
    def wait(self,condition,timeout):
        end=time.monotonic()+timeout
        while rclpy.ok() and not condition() and time.monotonic()<end:rclpy.spin_once(self,timeout_sec=.1)
        return condition()
    def init_pose(self,x,y):
        m=PoseWithCovarianceStamped();m.header.frame_id='map'
        m.pose.pose.position.x=x;m.pose.pose.position.y=y;m.pose.pose.orientation.w=1.
        m.pose.covariance[0]=.05;m.pose.covariance[7]=.05;m.pose.covariance[35]=.03
        for _ in range(5):
            m.header.stamp=self.get_clock().now().to_msg();self.initial.publish(m);rclpy.spin_once(self,timeout_sec=.2);time.sleep(.2)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--simulation-only',action='store_true',required=True)
    parser.add_argument('--mode',choices=['geometry','semantic'],default='geometry')
    parser.add_argument('--goal-x',type=float,default=2.);parser.add_argument('--goal-y',type=float,default=2.)
    parser.add_argument('--initial-x',type=float,default=0.);parser.add_argument('--initial-y',type=float,default=2.)
    parser.add_argument('--timeout',type=float,default=120.);parser.add_argument('--out',required=True);a=parser.parse_args()
    rclpy.init();node=Trial();start=time.monotonic();handle=None;success=False;status='not_started'
    try:
        if not node.wait(lambda:node.last is not None and math.isfinite(node.clearance) and
                         node.get_clock().now().nanoseconds>0,30):
            raise RuntimeError('No simulation sensors/clock')
        if not node.client.wait_for_server(timeout_sec=45):raise RuntimeError('Nav2 unavailable')
        node.init_pose(a.initial_x,a.initial_y)
        end=time.monotonic()+3
        while time.monotonic()<end:rclpy.spin_once(node,timeout_sec=.1)
        node.distance=0.;start=time.monotonic()
        g=NavigateToPose.Goal();g.pose.header.frame_id='map';g.pose.header.stamp=node.get_clock().now().to_msg()
        g.pose.pose.position.x=a.goal_x;g.pose.pose.position.y=a.goal_y;g.pose.pose.orientation.w=1.
        future=node.client.send_goal_async(g)
        if not node.wait(future.done,15):raise RuntimeError('Goal request timed out')
        handle=future.result()
        if not handle.accepted:raise RuntimeError('Goal rejected')
        result=handle.get_result_async()
        if not node.wait(result.done,a.timeout):raise RuntimeError('Navigation timed out')
        status=str(result.result().status);success=result.result().status==GoalStatus.STATUS_SUCCEEDED and node.distance>.2
    except Exception as exc:status=str(exc)
    finally:
        if handle is not None and handle.accepted and not success:
            future=handle.cancel_goal_async();node.wait(future.done,3)
        msg=Bool();msg.data=True;node.estop.publish(msg)
        rclpy.spin_once(node,timeout_sec=.2)
        collision_count=(len(node.collision_pairs)+node.collision_contact_samples
                         if node.collision_sensor_messages else None)
        report={'mode':a.mode,'success':success,'action_status':status,'distance_m':node.distance,
            'duration_wall_s':time.monotonic()-start,
            'min_lidar_range_m':node.clearance if math.isfinite(node.clearance) else None,
            'collision_count':collision_count,
            'collision_sensor_observed':bool(node.collision_sensor_messages),
            'collision_sensor_messages':node.collision_sensor_messages,
            'collision_pairs':sorted([' | '.join(pair) for pair in node.collision_pairs]),
            'note':'Controlled simulation trial; collision_count is the number of unique Gazebo contact pairs observed by the base collision sensor. LiDAR range is reported separately and is not used to infer collisions.'}
        path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
        node.destroy_node();rclpy.shutdown()
    if not success:raise SystemExit(1)
if __name__=='__main__':main()
