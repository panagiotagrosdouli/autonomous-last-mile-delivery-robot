"""Acceptance checks for the fixed, zero-yaw urban simulation fixture."""
import math

OWNERS = {
    '/cmd_vel': {'safety'},
    '/cmd_vel_requested': {'collision_monitor'},
    '/cmd_vel_smoothed': {'velocity_smoother'},
    '/cmd_vel_nav': {'controller_server', 'behavior_server'},
}


def validate_graph(graph):
    for topic, allowed in OWNERS.items():
        owners = graph.get(topic, [])
        required = {'controller_server'} if topic == '/cmd_vel_nav' else allowed
        if not required <= set(owners) <= allowed or len(owners) != len(set(owners)):
            raise ValueError(f'Unexpected publishers for {topic}: {owners}')


def arrival(initial, pose, distance, outbound):
    target = (initial[0] + (2. if outbound else 0.), initial[1])
    error = math.dist(pose, target)
    if not all(map(math.isfinite, (*initial, *pose, distance, error))) or distance < .5 or error > .5:
        raise ValueError(f'Leg failed: travel={distance}, endpoint error={error}')
    return error


def main():
    import json
    import time
    import rclpy
    rclpy.init()
    node = rclpy.create_node('command_graph_check')
    try:
        until = time.monotonic() + 8
        while time.monotonic() < until:
            rclpy.spin_once(node, timeout_sec=.1)
        graph = {}
        for topic in OWNERS:
            endpoints = node.get_publishers_info_by_topic(topic)
            graph[topic] = [e.node_name if e.node_namespace == '/' and
                            e.topic_type == 'geometry_msgs/msg/Twist' else 'unexpected endpoint'
                            for e in endpoints]
        print(json.dumps(graph, indent=2))
        validate_graph(graph)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
