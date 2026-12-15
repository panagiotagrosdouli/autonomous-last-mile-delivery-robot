"""Delivery, operator handoff, return, and cancellation in isolated Gazebo only."""
import argparse,json,math,time
from pathlib import Path
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool,String
from std_srvs.srv import Trigger
from scripts.mission_odometry import OdometryEvidence

class MissionTrial(Node):
    def __init__(self):
        super().__init__('delivery_mission_trial',parameter_overrides=[Parameter('use_sim_time',value=True)])
        self.state=None;self.states=[];self.state_arrival=None;self.evidence=OdometryEvidence()
        self.create_subscription(String,'/delivery/state',self.on_state,10)
        self.create_subscription(Odometry,'/odom',self.odom,10)
        self.stop=self.create_publisher(Bool,'/estop',10)
        self.mission_clients={name:self.create_client(Trigger,'/delivery/'+name) for name in ('start','handoff_complete','cancel')}
    def on_state(self,msg):
        if msg.data!=self.state:self.states.append(msg.data)
        self.state=msg.data;self.state_arrival=time.monotonic()
    def odom(self,msg):
        p=msg.pose.pose.position;twist=msg.twist.twist
        stamp=msg.header.stamp.sec*10**9+msg.header.stamp.nanosec
        self.evidence.observe(stamp,time.monotonic(),(p.x,p.y),math.hypot(twist.linear.x,twist.linear.y),twist.angular.z)
    def state_is(self,state):
        return self.state==state and self.state_arrival is not None and time.monotonic()-self.state_arrival<1.
    def stationary(self):
        return self.evidence.stationary(time.monotonic())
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
        self.wait(lambda:self.state_is(state) or self.state_is('stopped'),150,state)
        if not self.state_is(state):raise RuntimeError('Mission stopped before '+state)

def main():
    p=argparse.ArgumentParser();p.add_argument('--simulation-only',action='store_true',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    rclpy.init();n=MissionTrial();report={'success':False};start=time.monotonic()
    try:
        n.wait(lambda:n.state_is('idle') and n.stationary() and n.get_clock().now().nanoseconds>0,30,'simulation readiness')
        # Continue spinning during discovery; do not use a cached odometry sample.
        ready_after=time.monotonic()+1.
        n.wait(lambda:time.monotonic()>=ready_after and n.state_is('idle') and n.stationary(),5,'fresh stationary odometry')
        e=n.evidence;initial=e.pose;initial_travel=e.travel
        initial_invalid=e.invalid;initial_gaps=e.gaps
        n.request('start');n.wait_state('wait_handoff')
        n.wait(lambda:n.state_is('wait_handoff') and n.stationary(),10,'handoff stationary')
        report['outbound_distance_m']=e.travel-initial_travel
        report['handoff_stationary']=True
        handoff=e.pose;before_return=e.travel
        report['outbound_displacement_m']=math.dist(handoff,initial)
        if min(report['outbound_distance_m'],report['outbound_displacement_m'])<.5:raise RuntimeError('No meaningful outbound motion')
        n.request('handoff_complete');n.wait_state('complete')
        n.wait(lambda:n.state_is('complete') and n.stationary(),10,'return stationary')
        report['return_distance_m']=e.travel-before_return
        report['return_error_from_start_m']=math.dist(e.pose,initial)
        if report['return_distance_m']<.5 or report['return_error_from_start_m']>.5:raise RuntimeError('Return motion or position check failed')
        n.request('cancel');n.wait_state('stopped')
        n.wait(lambda:n.state_is('stopped') and n.stationary(),10,'post-completion stop stationary')
        report['post_completion_stop_latched']=True
        report['mission_invalid_odometry']=e.invalid-initial_invalid
        report['mission_odometry_gaps']=e.gaps-initial_gaps
        if report['mission_invalid_odometry'] or report['mission_odometry_gaps']:raise RuntimeError('Incomplete odometry evidence during mission')
        if n.states!=['idle','delivering','wait_handoff','returning','complete','stopped']:raise RuntimeError('Incomplete or unexpected observed mission sequence')
        report['success']=True
    except Exception as exc:report['error']=str(exc)
    finally:
        n.stop.publish(Bool(data=True))
        report['states']=n.states;report['wall_duration_s']=time.monotonic()-start
        report['odometry_samples']=n.evidence.samples;report['odometry_invalid_total']=n.evidence.invalid;report['odometry_gaps_total']=n.evidence.gaps
        report['note']='Simulation odometry and action states; stop after completion is not active-goal cancellation. No physical operation or collision count.'
        out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
        n.destroy_node();rclpy.shutdown()
    if not report['success']:raise SystemExit(1)
if __name__=='__main__':main()
