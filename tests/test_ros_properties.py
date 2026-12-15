"""Regression for startup exceptions from assignments to rclpy Node properties."""
import ast
from pathlib import Path


def test_node_property_collisions():
    # https://github.com/ros2/rclpy/blob/jazzy/rclpy/rclpy/node.py
    reserved = set('publishers subscriptions clients services timers guards waitables context default_callback_group handle'.split())
    root = Path(__file__).resolve().parents[1]
    classes = []
    for folder in ('scripts','ros2_ws/src/hermes_robot/hermes_robot'):
        for file in (root/folder).glob('*.py'):
            for cls in ast.walk(ast.parse(file.read_text())):
                if isinstance(cls, ast.ClassDef) and any(ast.unparse(b) in ('Node','rclpy.node.Node') for b in cls.bases):
                    classes.append(cls.name)
                    for attr in ast.walk(cls):
                        if (isinstance(attr,ast.Attribute) and isinstance(attr.ctx, ast.Store)
                                and isinstance(attr.value,ast.Name) and attr.value.id=='self'):
                            assert attr.attr not in reserved, f'{file.name}:{attr.lineno} shadows Node.{attr.attr}'
    assert {'Supervisor','MissionTrial'} <= set(classes)
