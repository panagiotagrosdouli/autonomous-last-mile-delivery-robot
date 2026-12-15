"""Explicitly started, simulation-only delivery/return supervisor."""
import math,time
import rclpy
from rclpy.node import Node
from rclpy.clock import Clock, ClockType
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from action_msgs.msg import GoalStatus
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool,String
from std_srvs.srv import Trigger
from .mission_policy import State,battery_action,on_success

class Supervisor(Node):
    def __init__(self):
        super().__init__('mission_supervisor')
        self.declare_parameter('simulation_only',False)
        if not self.get_parameter('simulation_only').value or not self.get_parameter('use_sim_time').value:raise RuntimeError('Simulation only; explicit sim time required')
        for k,v in [('goal_x',2.),('goal_y',2.),('home_x',0.),('home_y',2.)]:self.declare_parameter(k,v)
        self.declare_parameter('goal_timeout_s',120.)
        self.goal_timeout=float(self.get_parameter('goal_timeout_s').value)
        if not math.isfinite(self.goal_timeout) or self.goal_timeout<=0:raise ValueError('Invalid goal timeout')
        self.goal_deadline=math.inf
        self.state=State.IDLE;self.battery=float('nan');self.battery_stamp=-math.inf;self.stopped=False;self.stop_reason=None
        self.goal_handle=None;self.pending=False;self.return_pending=False
        self.client=ActionClient(self,NavigateToPose,'navigate_to_pose')
        self.state_pub=self.create_publisher(String,'/delivery/state',10)
        self.stop_pub=self.create_publisher(Bool,'/estop',10)
        self.create_subscription(BatteryState,'/battery_state',self.read_battery,10)
        self.create_subscription(Bool,'/estop',self.read_stop,10)
        self.create_service(Trigger,'/delivery/start',self.start)
        self.create_service(Trigger,'/delivery/handoff_complete',self.handoff)
        self.create_service(Trigger,'/delivery/cancel',self.cancel)
        # Battery and goal deadlines must still expire when simulation time stalls.
        self.watchdog_clock=Clock(clock_type=ClockType.STEADY_TIME)
        self.create_timer(.2,self.tick,clock=self.watchdog_clock)
    def read_battery(self,msg):self.battery=msg.percentage;self.battery_stamp=time.monotonic()
    def read_stop(self,msg):
        # halt() latches before publishing, preventing a loop on our own /estop.
        if msg.data and not self.stopped:self.halt('external_estop')
    def fresh(self):return time.monotonic()-self.battery_stamp<2.
    def start(self,req,res):
        allowed=self.state==State.IDLE and self.fresh() and math.isfinite(self.battery) and .25<self.battery<=1 and not self.stopped and self.client.server_is_ready() and self.get_clock().now().nanoseconds>0
        if allowed:allowed=self.send(State.DELIVERING)
        res.success=allowed;res.message='Mission requested' if allowed else 'Not ready';return res
    def handoff(self,req,res):
        allowed=self.state==State.WAIT_HANDOFF and battery_action(self.state,self.battery,self.fresh(),self.stopped)!='stop'
        if allowed:allowed=self.send(State.RETURNING)
        res.success=allowed;return res
    def cancel(self,req,res):
        self.halt('operator_cancel');res.success=True;return res
    def halt(self,reason='shutdown'):
        if not self.stopped:
            self.stop_reason=reason
            self.get_logger().warn(f'Mission stopped: state={self.state.value}, reason={reason}')
        self.state=State.STOPPED;self.stopped=True;self.return_pending=False
        self.stop_pub.publish(Bool(data=True))
        if self.goal_handle is not None:self.goal_handle.cancel_goal_async()
    def send(self,state):
        if self.pending or self.goal_handle is not None or not self.client.server_is_ready():self.halt('goal_dispatch_unavailable');return False
        self.state=state;self.pending=True;self.goal_deadline=time.monotonic()+self.goal_timeout
        prefix='goal' if state==State.DELIVERING else 'home'
        goal=NavigateToPose.Goal();goal.pose.header.frame_id='map';goal.pose.header.stamp=self.get_clock().now().to_msg()
        goal.pose.pose.position.x=self.get_parameter(prefix+'_x').value;goal.pose.pose.position.y=self.get_parameter(prefix+'_y').value;goal.pose.pose.orientation.w=1.
        try:self.client.send_goal_async(goal).add_done_callback(self.accepted)
        except Exception as exc:
            self.pending=False;self.halt(f'goal_dispatch_exception:{type(exc).__name__}');return False
        self.get_logger().info(f'Goal requested: {state.value}, x={goal.pose.pose.position.x}, y={goal.pose.pose.position.y}')
        return True
    def accepted(self,future):
        self.pending=False
        try:self.goal_handle=future.result()
        except Exception as exc:self.halt(f'goal_acceptance_exception:{type(exc).__name__}');return
        if not self.goal_handle.accepted:self.goal_handle=None;self.halt('goal_rejected');return
        self.get_logger().info('Navigation goal accepted')
        self.goal_handle.get_result_async().add_done_callback(self.done)
        if self.stopped or self.return_pending:self.goal_handle.cancel_goal_async()
    def done(self,future):
        self.goal_handle=None;self.goal_deadline=math.inf
        if self.stopped:return
        try:
            wrapped=future.result();status=wrapped.status
            self.get_logger().info(f'Navigation result: status={status}, error_code={getattr(wrapped.result,"error_code",None)}, error_msg={getattr(wrapped.result,"error_msg",None)}')
        except Exception as exc:self.halt(f'goal_result_exception:{type(exc).__name__}');return
        if self.return_pending:
            self.return_pending=False
            if status in (GoalStatus.STATUS_CANCELED,GoalStatus.STATUS_SUCCEEDED) and battery_action(self.state,self.battery,self.fresh(),self.stopped)!='stop':self.send(State.RETURNING)
            else:self.halt(f'low_battery_return_failed:{status}')
        elif status==GoalStatus.STATUS_SUCCEEDED:self.state=on_success(self.state)
        else:self.halt(f'navigation_result:{status}')
    def tick(self):
        self.state_pub.publish(String(data=self.state.value))
        if self.state not in (State.DELIVERING,State.WAIT_HANDOFF,State.RETURNING):return
        if (self.pending or self.goal_handle is not None) and time.monotonic()>self.goal_deadline:
            self.get_logger().error('Navigation goal deadline exceeded');self.halt('goal_deadline');return
        action=battery_action(self.state,self.battery,self.fresh(),self.stopped)
        if action=='stop':self.halt('battery_or_estop_policy')
        elif action=='return' and not self.return_pending:
            if self.pending or self.goal_handle is not None:
                self.return_pending=True
                if self.goal_handle is not None:self.goal_handle.cancel_goal_async()
            else:self.send(State.RETURNING)
def main():
    rclpy.init();n=Supervisor()
    try:rclpy.spin(n)
    finally:n.halt();n.destroy_node();rclpy.shutdown()
