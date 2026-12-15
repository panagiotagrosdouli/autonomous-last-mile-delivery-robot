"""Static regression: never assign to inherited read-only rclpy Node properties."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESERVED = {"handle", "clients", "publishers", "subscriptions", "services", "timers", "context", "executor", "guards", "waitables"}

def test_mission_nodes_do_not_shadow_node_properties():
    for path in (ROOT/"ros2_ws/src/hermes_robot/hermes_robot/mission_supervisor.py",
                 ROOT/"scripts/delivery_mission_trial.py"):
        tree=ast.parse(path.read_text())
        assignments={n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute)
                     and isinstance(n.ctx,ast.Store) and isinstance(n.value,ast.Name)
                     and n.value.id=="self"}
        assert not assignments & RESERVED, (path,assignments & RESERVED)
