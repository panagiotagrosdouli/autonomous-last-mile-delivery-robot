"""Acceptance checks for the fixed, zero-yaw urban simulation fixture."""
import math

OWNERS = {
    '/cmd_vel': {'safety'},
    '/cmd_vel_requested': {'collision_monitor'},
    '/cmd_vel_smoothed': {'velocity_smoother'},
    '/cmd_vel_nav': {'controller_server', 'behavior_server', 'docking_server'},
}


CONSUMERS = {'/cmd_vel': 'ros_gz_bridge', '/cmd_vel_requested': 'safety',
             '/cmd_vel_smoothed': 'collision_monitor', '/cmd_vel_nav': 'velocity_smoother'}


def validate_graph(graph):
    for topic, allowed in OWNERS.items():
        owners = graph.get(topic, [])
        required = {'controller_server'} if topic == '/cmd_vel_nav' else allowed
        # Each TimedBehavior creates its own TwistPublisher on the same node.
        unique = [x for x in owners if x != 'behavior_server']
        if not required <= set(owners) <= allowed or len(unique) != len(set(unique)):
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
        consumers = {}
        for topic in OWNERS:
            consumers[topic] = [e.node_name for e in node.get_subscriptions_info_by_topic(topic)
                                if e.node_namespace=='/' and e.topic_type=='geometry_msgs/msg/Twist']
        print(json.dumps(dict(publishers=graph,subscribers=consumers), indent=2))
        nodes = node.get_node_names_and_namespaces()
        for topic, owners in graph.items():
            for owner in set(owners):
                if nodes.count((owner,'/')) != 1:
                    raise ValueError(f'Ambiguous owner {owner}')
            if CONSUMERS[topic] not in consumers[topic]:
                raise ValueError(f'Missing expected consumer for {topic}')
        validate_graph(graph)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
