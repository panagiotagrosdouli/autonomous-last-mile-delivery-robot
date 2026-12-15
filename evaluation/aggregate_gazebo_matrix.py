"""Summarize six actual Gazebo trial artifacts without inventing missing metrics."""
import argparse
import csv
import json
import math
import statistics
from pathlib import Path

MODES = ("geometry", "semantic")
GOALS = (1, 2, 3)

def number(value, name):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f"Invalid {name}: {value!r}")
    return value

def read_trial(root, mode, goal):
    folder = Path(root) / f"thesis-{mode}-goal-{goal}"
    row = dict(mode=mode, goal_x=goal, goal_y=2, status="missing",
               success=None, distance_m=None, duration_wall_s=None,
               min_lidar_range_m=None, collision_count=None, action_status=None,
               checkpoint_sha256=None)
    report = folder/"navigation_trial.json"
    if not report.is_file():
        row["status"] = "no_trial_report" if folder.is_dir() else "missing_artifact"
        return row
    try:
        config = dict(item.split("=", 1) for item in (folder/"trial_config.txt").read_text().split())
        if config != {"mode":mode,"goal_x":str(goal),"goal_y":"2"}:
            raise ValueError("Artifact trial configuration differs from expected matrix cell")
        trial = json.loads(report.read_text())
        if trial["mode"] != mode or type(trial["success"]) is not bool:
            raise ValueError("Wrong trial mode or invalid success flag")
        distance = number(trial["distance_m"],"distance")
        duration = number(trial["duration_wall_s"],"wall duration")
        clearance = trial["min_lidar_range_m"]
        if clearance is not None:
            number(clearance,"minimum raw LiDAR range")
        if trial["success"] and (str(trial["action_status"]) != "4" or distance <= .2):
            raise ValueError("Inconsistent success evidence")
        if trial.get("collision_count") is not None:
            raise ValueError("Unexpected collision metric; verify actual instrumentation separately")
        digest = None
        if mode == "semantic":
            digest = (folder/"checkpoint_sha256.txt").read_text().split()[0]
            if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError("Invalid checkpoint hash")
        row.update(status="observed", success=trial["success"], distance_m=distance,
                   duration_wall_s=duration, min_lidar_range_m=clearance,
                   action_status=str(trial["action_status"]), checkpoint_sha256=digest)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        row.update(status="invalid_report",action_status=str(exc))
    return row

def aggregate(root):
    rows = [read_trial(root, m, g) for m in MODES for g in GOALS]
    groups = {}
    for mode in MODES:
        observed = [r for r in rows if r["mode"] == mode and r["status"] == "observed"]
        success = sum(r["success"] for r in observed)
        groups[mode] = {
            "planned": len(GOALS), "observed": len(observed), "successes": success,
            "observed_failures": len(observed)-success,
            "missing_or_invalid": len(GOALS)-len(observed),
            "observed_success_fraction": success/len(observed) if observed else None,
            "mean_distance_m": statistics.mean(r["distance_m"] for r in observed) if observed else None,
            "mean_wall_duration_s": statistics.mean(r["duration_wall_s"] for r in observed) if observed else None}
    semantic = [r for r in rows if r["mode"] == "semantic" and r["status"] == "observed"]
    hashes = sorted({r["checkpoint_sha256"] for r in semantic})
    complete = all(r["status"] == "observed" for r in rows)
    return {"complete":complete, "same_semantic_checkpoint":len(hashes)==1 if len(semantic)==3 else None,
            "semantic_checkpoint_hashes":hashes,"groups":groups,"trials":rows,
            "note":"Three distinct goals per method, not statistical replicates. Missing/invalid reports are not successes or measured failures. Raw LiDAR range is not footprint clearance. Collision count was not measured."}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artifacts",required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--run-id",required=True,type=int)
    a = p.parse_args()
    if a.run_id <= 0:
        p.error("run-id must be positive")
    result = aggregate(a.artifacts)
    result["source_run_id"] = a.run_id
    out = Path(a.out)
    out.mkdir(parents=True,exist_ok=False)
    (out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    with (out/"trials.csv").open("w",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=list(result["trials"][0]))
        w.writeheader()
        w.writerows(result["trials"])
    print(json.dumps(result,indent=2,allow_nan=False))
    if not result["complete"] or result["same_semantic_checkpoint"] is not True:
        raise SystemExit(2)

if __name__ == "__main__":
    main()
