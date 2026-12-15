# Physical prototype validation gates — HERMES

All gates initially NOT PASSED unless supported by signed physical evidence. Existing simulation, concept CAD, preliminary BOM, reference firmware, read-only serial bench and external UGV data do not establish physical Hermes validation. No CI or AI may authorize physical energization or actuator motion.

| Gate | Required evidence | Approval |
|---|---|---|
| G0 Requirements | Owner-signed mass, payload, dimensions, terrain, grade, speed, runtime, budget, test area | Owner |
| G1 Engineering | Selected datasheets, reviewed CAD, structural/stability/traction calculations, power budget, wiring, component ratings, risk assessment, test limits | Mechanical/electrical reviewer |
| G2 Procurement | Exact purchased part numbers, verified received items, compatible charger/BMS/driver and independent E-stop | Owner/reviewer |
| G3 Mechanical | Fasteners, retention, cable routing, enclosure, load/CG, tip-risk inspection | On-site reviewer |
| G4 Electrical | Qualified de-energized inspection of polarity, protection, isolation, rails/current ratings, controlled commissioning plan | Electrical reviewer |
| G5 Logic-only bench | Motor power isolated; disarmed boot, rejects invalid commands, watchdog and diagnostics, read-only sensors | On-site operator |
| G6 Unloaded motor bench | Secured wheels clear of ground, exclusion zone, independent E-stop verified, supervised current-limited directions/encoders/stopping/fault-latch tests | Operator/safety reviewer |
| G7 Low-speed motion | Closed private area, physical E-stop, measured stopping distance, bounded commands, comms and sensor fault tests | Safety reviewer |
| G8 Calibration | Actual intrinsic/extrinsic/encoder/IMU calibration, time sync, TF, odometry and independent ground truth where available | Robotics reviewer |
| G9 Controlled autonomy | Surrogate pedestrian and obstacle tests, safe aborts, contact ground truth, repeatability, approved test plan | Safety reviewer |
| G10 Mission | Actual delivery/handoff/return in approved closed area, rosbag, mission log, metrics, authorized video if available | Owner/operator |

For every gate record requirement version, exact hardware inventory, firmware/ROS commits, protocol, criteria defined before test, conditions, raw logs, observed metrics, outcome (not_started/blocked/failed/passed), reviewer, review date and corrective action. Keep failed attempts. No fabricated signatures.

Stop on unexpected motion, lost control, abnormal temperature/current, damaged insulation, failed E-stop, sensor or communication fault, or entry into exclusion zone. Follow approved site procedure; no automatic restart. This is a research commissioning framework, not certification or a substitute for electrical/mechanical review.

Present blockers: actual budget, payload, site and hardware not confirmed; part numbers and ratings not finalized; no actual HERMES assembly, electrical verification, calibration or motion evidence. Read-only serial bench stays read-only. Complete independent software/data work while physical gates are blocked.
