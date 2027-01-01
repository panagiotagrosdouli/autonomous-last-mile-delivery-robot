# HERMES — acceptance matrix (2026-12-15)

Scope: research software and controlled simulation, not physical robot certification. This matrix follows the thesis requirements and the extended master prompt. Status is based on observed evidence, not on file existence.

| Requirement | Evidence / status | Remaining acceptance |
|---|---|---|
| Literature review and methodology | Greek research_protocol_el.md with DOI/source links and explicit domain/benchmark caveats | Expand the literature matrix for the remaining architectures and compare only matched protocols |
| Real annotated data | WalkScapes PNG pilot, 128/32/32; matched source manifests and measured reports | Complete full PNG/JPEG official 1057/224/222 experiment; independent robot-view test; Mapillary/other authorized annotations |
| Six core classes | Road, sidewalk, person, merged vehicle/train, crossing observed in WalkScapes | Distinct car and traffic-light validation; report source ontology and all class supports |
| All 13 classes | Taxonomy and mapping code exist | Distinct GT for curb, bicycle, building, signal; no claim of recognition |
| Custom annotations | Capture and annotation procedure implemented/documented | Actual operator-approved camera sessions and manually reviewed masks, not fabricated labels |
| Model experiments | 4 fine-tuned architectures + pretrained baseline tested on the same 32-image subset | B2/B3 and other requested models, full data, 3 seeds, authorized GPU resources; independent test after recipe freeze |
| Quantitative results | Archived real-image confusion matrices, metrics and CPU timings; independent arithmetic/manifest audit | Full-data repeated-seed and per-scene uncertainty; target edge hardware profile |
| Qualitative results | Visualization code exists | Run inference on real test images and produce panels, subject to license/privacy |
| ROS packages / sensors | Latest ROS/Gazebo build and unit validation passed in contact-instrumentation PR #24 (run 53192967712); Gazebo sensor and pretrained RGB-D runtime passed | Fine-tuned replay and live integration |
| SLAM / EKF | Actual observed grid export and topic integration passed; unknown encoding corrected offline | Reload exact corrected map in runtime; independent ground-truth ATE/RPE |
| Nav2 geometry | Latest controlled simulator run passed in branch run 53182922229 with strict command publisher checks | Matched repeated trials with the merged Gazebo contact instrumentation |
| Nav2 semantic | Bounded TF synchronization fix passed end-to-end semantic navigation in run 53188401720 | Matched repeated semantic/geometry trials with the merged Gazebo contact instrumentation |
| Delivery & return | Corrected branch mission run passed in 53182922141, including outbound, handoff, return and cancellation checks | Repeat under final semantic checkpoint, confirm `/contacts` observation, and retain measured artifact |
| Safety | Seven software motion/E-stop/watchdog checks passed in simulation | More fault injection; retain fail-closed semantics, no physical safety certification |
| ONNX | PIDNet synthetic smoke and fine-tuned SegFormer synthetic input equivalence | Real-image equivalence and target TensorRT latency |
| Real physical rosbag | Hunter UGV 1.423 GB archive, checksum verified, 207345 serialized sensor records read | Sensor-specific decoding, actual replay and calibrated independent localization benchmark |
| Gazebo dataset | Capture workflow configured | Completed bag, metadata and measured rates |
| Hardware | Preliminary CAD/BOM/firmware and sizing | Mechanical/electrical review, procurement, calibration and physical test |
| End-to-end | Components tested separately | One verified combined mission with the final trained checkpoint and appropriate map; no simultaneous competing map->odom publishers |
| Research report | Drafts, source links, archived evidence and reproducibility instructions | Final report only after new experiments; clearly separate exploratory and confirmatory results |

## Current run references
- [Latest branch CI](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/53188401659)
- [Contact instrumentation PR validation](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/53192967712)
- [Latest branch semantic navigation](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/53188401720)
- [Latest branch geometry navigation](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/53182922229)
- [Latest branch delivery mission](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/53182922141)
- [Latest semantic navigation run](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/53188401720)
- [Full dataset retry](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49524159364)
- [Pedestrian-focused validation ablation](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49523039450)
- [Mission retry](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49524159411)
- [Gazebo dataset capture](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49522656737)
- [Semantic navigation diagnostics retry](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49526180220)
- [Trained checkpoint ROS replay retry](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49526390329)

These links identify attempts, not successful conclusions. Check the actual run and archive the result before upgrading any status. No accuracy target is guaranteed; no test-set tuning, hidden failures or artificial measurements.
