"""Offline regression tests for the simulation-only BT acknowledgement option."""
import subprocess
import sys
import yaml


def test_bt_ack_timeout_is_opt_in_and_simulation_only(tmp_path):
    base = tmp_path / "base.yaml"
    out = tmp_path / "generated.yaml"
    config = {
        name: {name: {"ros__parameters": {"plugins": ["inflation_layer"]}}}
        for name in ("local_costmap", "global_costmap")
    }
    config["bt_navigator"] = {"ros__parameters": {"default_server_timeout": 20}}
    base.write_text(yaml.safe_dump(config))
    command = [sys.executable, "-m", "scripts.nav2_config",
               "--base", str(base), "--out", str(out)]
    subprocess.run(command, check=True)
    assert yaml.safe_load(out.read_text())["bt_navigator"]["ros__parameters"]["default_server_timeout"] == 20
    subprocess.run(command + ["--simulation-initial-pose", "--bt-ack-timeout-ms", "2000"], check=True)
    assert yaml.safe_load(out.read_text())["bt_navigator"]["ros__parameters"]["default_server_timeout"] == 2000
    for args in (["--bt-ack-timeout-ms", "2000"],
                 ["--simulation-initial-pose", "--bt-ack-timeout-ms", "0"],
                 ["--simulation-initial-pose", "--bt-ack-timeout-ms", "5001"]):
        result = subprocess.run(command + args, capture_output=True)
        assert result.returncode == 2
