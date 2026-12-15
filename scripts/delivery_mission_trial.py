"""Delivery, operator handoff, return, and cancellation in isolated Gazebo only."""
import argparse,json,math,time
from pathlib import Path
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool,String
from sensor_msgs.msg import BatteryState
from std_srvs.srv import Trigger

class MissionTrial(Node):
    def __init__(self):
        super().__init__('delivery_mission_trial',parameter_overrides=[Parameter('use_sim_time',value=True)])
        self.state=None;self.states=[];self.pose=None;self.speed=None;self.travel=0.
        self.battery=None;self.battery_received=None
        self.create_subscription(BatteryState,'/battery_state',self.on_battery,10)
        self.create_subscription(String,'/delivery/state',self.on_state,10)
        self.create_subscription(Odometry,'/odom',self.odom,10)
        self.stop=self.create_publisher(Bool,'/estop',10)
        self.mission_clients={name:self.create_client(Trigger,'/delivery/'+name) for name in ('start','handoff_complete','cancel')}
    def on_battery(self,msg):
        self.battery=float(msg.percentage);self.battery_received=time.monotonic()
    def ready(self):
        return (self.state=='idle' and self.pose is not None and self.get_clock().now().nanoseconds>0
                and self.battery is not None and math.isfinite(self.battery) and .25<self.battery<=1
                and self.battery_received is not None and time.monotonic()-self.battery_received<2
                and all(c.service_is_ready() for c in self.mission_clients.values()))
    def on_state(self,msg):
        if msg.data!=self.state:self.states.append(msg.data)
        self.state=msg.data
    def odom(self,msg):
        p=msg.pose.pose.position;cur=(p.x,p.y)
        if self.pose is not None:self.travel+=math.dist(cur,self.pose)
        self.pose=cur;self.speed=abs(msg.twist.twist.linear.x)+abs(msg.twist.twist.angular.z)
    def wait(self,predicate,timeout,description):
        until=time.monotonic()+timeout
        while rclpy.ok() and time.monotonic()<until:
            if predicate():return
            rclpy.spin_once(self,timeout_sec=.15)
        raise RuntimeError(f'Timeout: {description}, state={self.state}')
    def request(self,name):
        client=self.mission_clients[name]
        if not client.wait_for_service(timeout_sec=15):raise RuntimeError('Unavailable '+name)
        future=client.call_async(Trigger.Request())
        self.wait(future.done,10,name)
        if not future.result().success:raise RuntimeError(f'Rejected {name}: {future.result().message}')
    def wait_state(self,state):
        self.wait(lambda:self.state in (state,'stopped'),150,state)
        if self.state!=state:raise RuntimeError('Mission stopped before '+state)

def main():
    p=argparse.ArgumentParser();p.add_argument('--simulation-only',action='store_true',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    rclpy.init();n=MissionTrial();report={'success':False};start=time.monotonic()
    try:
        n.wait(n.ready,45,'simulation readiness (state, odometry, clock, fresh battery, services)')
        initial=n.pose;initial_travel=n.travel
        n.request('start');n.wait_state('wait_handoff')
        n.wait(lambda:n.speed is not None and n.speed<.05,10,'handoff stationary')
        report['outbound_distance_m']=n.travel-initial_travel
        report['handoff_stationary']=True
        handoff=n.pose;before_return=n.travel
        if report['outbound_distance_m']<.5:raise RuntimeError('No meaningful outbound motion')
        n.request('handoff_complete');n.wait_state('complete')
        n.wait(lambda:n.speed is not None and n.speed<.05,10,'return stationary')
        report['return_distance_m']=n.travel-before_return
        report['return_error_from_start_m']=math.dist(n.pose,initial)
        if report['return_distance_m']<.5 or report['return_error_from_start_m']>.5:raise RuntimeError('Return motion or position check failed')
        n.request('cancel');n.wait_state('stopped')
        report['cancel_stopped']=True
        report['success']=True
    except Exception as exc:report['error']=str(exc)
    finally:
        n.stop.publish(Bool(data=True))
        report['states']=n.states;report['wall_duration_s']=time.monotonic()-start
        report['readiness_diagnostics']={'state':n.state,'odometry_received':n.pose is not None,'clock_ns':n.get_clock().now().nanoseconds,'battery_received':n.battery_received is not None,'services':{k:v.service_is_ready() for k,v in n.mission_clients.items()}}
        report['note']='Simulation odometry and action states; no physical operation or collision count.'
        out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
        n.destroy_node();rclpy.shutdown()
    if not report['success']:raise SystemExit(1)
if __name__=='__main__':main()
