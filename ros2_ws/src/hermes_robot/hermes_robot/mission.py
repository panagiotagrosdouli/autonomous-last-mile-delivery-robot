import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose

def main():
    rclpy.init(); node=Node('delivery_mission')
    node.declare_parameter('goal_x',0.0); node.declare_parameter('goal_y',2.0)
    client=ActionClient(node,NavigateToPose,'navigate_to_pose')
    try:
        if not client.wait_for_server(timeout_sec=15.0):
            raise RuntimeError('Nav2 unavailable')
        goal=NavigateToPose.Goal()
        goal.pose.header.frame_id='map'; goal.pose.header.stamp=node.get_clock().now().to_msg()
        goal.pose.pose.position.x=node.get_parameter('goal_x').value
        goal.pose.pose.position.y=node.get_parameter('goal_y').value
        goal.pose.pose.orientation.w=1.0
        future=client.send_goal_async(goal); rclpy.spin_until_future_complete(node,future)
        handle=future.result()
        if not handle.accepted: raise RuntimeError('Goal rejected')
        result=handle.get_result_async(); rclpy.spin_until_future_complete(node,result)
        node.get_logger().info('Action status: '+str(result.result().status))
    finally: node.destroy_node(); rclpy.shutdown()
