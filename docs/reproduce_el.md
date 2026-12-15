# Οδηγός αναπαραγωγής και επίδειξης

Εκτελέστε από τη ρίζα του αποθετηρίου σε Ubuntu 24.04. Χρησιμοποιήστε ανεξάρτητο περιβάλλον Python 3.12 για την έρευνα εικόνας. Το NumPy 2 του πειράματος CPU μπορεί να είναι ασύμβατο με το δυαδικό cv_bridge του Jazzy. Για τους κόμβους ROS χρησιμοποιήστε το χωριστό περιβάλλον του bootstrap. Μην αντιγράφετε φωτογραφίες, βάρη ή αρχεία καταγραφής με προσωπικά δεδομένα σε δημόσιο αποθετήριο.

## 1. Αριθμητικός έλεγχος χωρίς δεδομένα

```bash
git clone -b research/hermes-validation-d3c64f3 https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot.git
cd autonomous-last-mile-delivery-robot
git rev-parse HEAD
python3 -m venv .trainenv
source .trainenv/bin/activate
pip install -r requirements-pilot-cpu.txt
python -m compileall -q training evaluation scripts hardware ros2_ws/src
python -m pytest -q tests
python scripts/validate_structure.py
python -m evaluation.audit_archived_reports experiments/results/walkscapes_{matched_baseline,segformer,deeplabv3plus,lraspp,pidnet}.json
python -m evaluation.pilot_summary experiments/results/validation18
python -m evaluation.pilot_plot
python -m hardware.design
python -m hardware.stability
```

Η αναφορά υπολογίζεται εκ νέου από τους πίνακες σύγχυσης ανά εικόνα. Το τεστ ROS παραλείπεται όταν λείπει το rclpy. Η κατασκευή του Docker αφορά το περιβάλλον ROS χωρίς βάρη ή ιδιωτικά δεδομένα. Προαιρετικός έλεγχος με `docker build -t hermes-jazzy . && docker run --rm --network none hermes-jazzy`. Η εικόνα βάσης είναι μεταβαλλόμενη. Για μακροχρόνια αναπαραγωγή αποθηκεύστε το digest της εικόνας και τα `pip freeze`, `dpkg-query -W`.

## 2. Πραγματικές φωτογραφίες

Η λήψη προϋποθέτει αποδοχή της [CC BY-NC 4.0 των δημιουργών](https://github.com/KNSyNAPS-org/walkscapes-dataset-data) για μη εμπορική έρευνα. Διατηρήστε το source.json. Κάθε λήψη χρειάζεται κενό φάκελο. Η σειρά των αρχικών κατατμήσεων παραμένει ανεξάρτητη ανά split με seed 42. Ο έλεγχος ακεραιότητας χρησιμοποιεί Git blob SHA σε κάθε πρωτότυπο και SHA-256 για τα παράγωγα ζεύγη κατά την αξιολόγηση. Η συλλογή είναι των K. Chabros και συν., 2026, DOI 10.3390/app16199781. Έγιναν αλλαγή μεγέθους και συγχώνευση ετικετών.

```bash
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
mkdir -p results
P=datasets/processed/pilot24
D=datasets/processed/full1024
python -m scripts.download_walkscapes --out "$P" --formats all --train 24 --val 8 --test 8 --max-side 640 --accept-research-terms
bash scripts/install_pidnet.sh
bash scripts/pilot_validation.sh "$P"
python -m scripts.download_walkscapes --out "$D" --formats all --train 1057 --val 224 --test 222 --max-side 1024 --accept-research-terms
python -m scripts.audit_dataset --data "$D" > results/coverage.json
for seed in 42 43 44; do
  ck="results/b0-$seed.pt"
  python -m training.train --data "$D" --model segformer --seed "$seed" --height 128 --width 256 --epochs 1 --batch 4 --dice-weight .3 --out "$ck"
  python -m evaluation.evaluate --data "$D" --checkpoint "$ck" --split val --bootstrap 1000 --per-image-out "$ck.matrices" > "$ck.json"
  python -m scripts.check_model_report "$ck" "$ck.json"
done
```

Η πρώτη διαδικασία εξετάζει έξι μοντέλα. Η δεύτερη ελέγχει μία εποχή πλήρους κάλυψης δεδομένων σε CPU. Η εκτέλεση με τρία seeds δεν παρέχει τρεις ανεξάρτητες διαδρομές. Για κύριο πρωτόκολλο απαιτούνται περιβάλλον PyTorch με CUDA και ο ίδιος ελεγχόμενος κατάλογος D. Εκτελέστε `bash scripts/research_gpu.sh "$D" 100 2` για 512 × 1024 με AMP, cosine LR και πρόωρη διακοπή. Η εντολή αρνείται σιωπηλή υποκατάσταση της GPU από CPU. Οι αναφορές μετρήσεων δεν πρέπει να αναμειχθούν με τα αποτελέσματα του πειράματος μίας εποχής. Μόλις παγιωθούν αρχιτεκτονική, loss, όρια και checkpoint, για το ανεξάρτητο test χρησιμοποιήστε `python -m evaluation.evaluate --data "$D" --checkpoint "$CK" --split test --bootstrap 2000 --per-image-out results/final_matrices.json > results/final.json`. Κάποιες φωτογραφίες του επίσημου test έχουν ήδη χρησιμοποιηθεί σε δημοσιευμένο πιλοτικό πείραμα. Για ανεξάρτητη επιβεβαίωση χρειάζονται επιπλέον διαδρομές.

## 3. Jazzy και Gazebo Harmonic

Προαπαιτούμενα είναι το [ROS 2 Jazzy](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html) και ενεργό αποθετήριο πακέτων ROS. Ανοίξτε νέο τερματικό χωρίς ενεργό περιβάλλον εκπαίδευσης. Καμία φυσική συσκευή ή άλλος εκδότης εντολών δεν πρέπει να συμμετέχει. Κάθε δοκιμή ξεκινά νέο προσομοιωτή. Εκτελείτε διαδοχικά και διατηρείτε τους φακέλους ακόμη και σε αποτυχία.

```bash
bash scripts/bootstrap.sh
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=71
python3 -m pytest -q tests/ros/test_watchdog_clock.py
bash scripts/simulation_check.sh
bash scripts/stack_check.sh
bash scripts/record_gazebo_dataset.sh results/gazebo_capture
HERMES_RESULTS=results/geometry bash scripts/navigation_check.sh geometry
HERMES_RESULTS=results/cancel bash scripts/navigation_check.sh cancel
HERMES_RESULTS=results/delivery bash scripts/navigation_check.sh mission
python3 -m scripts.paired_navigation --simulation-only --seeds 42 43 44 --out results/pairs
```

Στο τελευταίο πείραμα οι αναφορές καταγράφουν κάθε ζεύγος, την εναλλαγή σειράς και τον κωδικό εξόδου. Απουσία αναφοράς σημαίνει άγνωστη έκβαση πλοήγησης. Το seed αφορά το Gazebo, χωρίς εγγύηση ντετερμινισμού του DDS. Το προεπιλεγμένο μοντέλο για τις συγκρίσεις είναι το Cityscapes. Για παγιωμένο μοντέλο ορίστε `export HERMES_CHECKPOINT="$CK"` πριν από τη σύγκριση. Διατηρείτε ίδιο χάρτη, αρχική θέση και στόχο. Η προαιρετική δεύτερη σκηνή ανοίγει με `ros2 launch hermes_robot simulation.launch.py scene:=district.sdf seed:=42`. Παράγετε τον αντίστοιχο χάρτη με `python3 -m scripts.world_map --scene district.sdf --out /tmp/district`. Μην χρησιμοποιείτε χάρτη άλλης σκηνής.

## 4. Συνδυασμένη επίδειξη και χειριστής

Οι ακόλουθες εντολές χρησιμοποιούν συγκεκριμένο ερευνητικό checkpoint αποκλειστικά για προσομοίωση. Η αναφορά επικύρωσης ελέγχει ταυτότητα αρχείου και συνόλου. Δεν αποδεικνύει καταλληλότητα για αυτόνομη κίνηση.

```bash
D=datasets/processed/full1024
CK="$PWD/results/b0-42.pt"
.trainenv/bin/python -m evaluation.export_onnx --checkpoint "$CK" --out results/b0.onnx
.trainenv/bin/python -m evaluation.verify_onnx --checkpoint "$CK" --onnx results/b0.onnx --data "$D" --split val --count 8
bash scripts/perception_ros_check.sh "$CK"
HERMES_RGBD_PROFILE=standard HERMES_OPERATOR=1 HERMES_RESULTS=results/combined bash scripts/semantic_navigation_check.sh mission "$CK" "$CK.json"
```

Τοποθετήστε την επιβεβαίωση `HANDOFF` στο τερματικό μόνον όταν ζητηθεί μετά την άφιξη και την ακινητοποίηση. Διατίθενται 90 s. Χωρίς τη μεταβλητή χειριστή το σενάριο εκτελεί προγραμματισμένη κλήση υπηρεσίας. Σε χωριστό τερματικό με τα ίδια setup, εγκατεστημένα python3-tk και python3-pil.imagetk, εκτελέστε `ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=74 python3 -m scripts.operator_panel`. Το πεδίο επικάλυψης χρειάζεται `ros2 run hermes_robot overlay` στο ίδιο domain. Το πλήκτρο διακοπής υποβάλλει αίτημα. Επιβεβαιώστε την ακινησία στην οδομετρία. Μετά από σφάλμα τερματίστε τη δοκιμή και ελέγξτε πρώτα τα logs. Μην παρακάμπτετε το όριο των 0,5 s.

Για ανεξάρτητο replay πραγματικών εικόνων χρησιμοποιήστε `bash scripts/replay_real_images_ros.sh "$D" "$CK"` μόνο μετά το πάγωμα του πρωτοκόλλου test. Στο domain 75 κάθε μάσκα αντιστοιχεί στην αρχική χρονική σήμανση και στο frame της εικόνας. Δεν δημοσιεύονται εντολές κίνησης. Για σφάλμα εντοπισμού χρησιμοποιήστε `python -m evaluation.localization aligned.csv` με επικεφαλίδα t,x,y,yaw,gt_x,gt_y,gt_yaw, κοινό πλαίσιο, συγχρονισμένες σειρές, s, m και rad. Ο εκτιμητής και η αναφορά πρέπει να προέρχονται από διαφορετικές πηγές.

## 5. Πραγματική καταγραφή και edge

```bash
python -m pip install rosbags==0.11.11
python -m scripts.download_malaga_bag --accept-license --out datasets/raw/hunter
python -m scripts.hunter_headers datasets/raw/hunter/etsii_rosbag.zip > results/hunter_headers.json
python3 -m scripts.audit_rosbag --bag datasets/raw/hunter/extracted/etsii_rosbag --storage sqlite3 --out results/bag.json
python -m evaluation.benchmark_onnx --model results/b0.onnx --runs 100
bash scripts/tensorrt_benchmark.sh results/b0.onnx results/b0.engine
```

Η πρώτη εντολή αφορά απομονωμένο περιβάλλον Python. Η επιθεώρηση με rosbag2_py χρειάζεται το Jazzy. Το TensorRT απαιτεί συμβατή συσκευή και εγκατάσταση του trtexec. Καταγράψτε συσκευή, JetPack, CUDA, κατάσταση ισχύος και θερμοκρασία. Δεν προκύπτει απόδοση Jetson από τη δοκιμή CPU. Για INT8 εκκρεμούν αντιπροσωπευτική βαθμονόμηση αποκλειστικά από train και επανέλεγχος ανά κλάση.

## 6. Έλεγχος του παγιωμένου πειράματος μίας εποχής

Η έκδοση 78f5cf5f585fd78e58f21f5b610e317d11ee1401 κατέγραψε το [πρωτόκολλο](../experiments/results/full_cpu/protocol.md) και τα τρία hashes πριν από την αξιολόγηση test. Στο περιβάλλον της ενότητας 2 με τα ίδια D και ck, η πλήρης διαδικασία ήταν η εξής.

```bash
mkdir -p results/test
for seed in 42 43 44; do
  ck="results/b0-$seed.pt"
  python -m scripts.check_model_report "$ck" "$ck.json"
  python -m evaluation.evaluate --data "$D" --checkpoint "$ck" --split test --bootstrap 1000 --per-image-out "results/test/b0-$seed.matrices" > "results/test/b0-$seed.json"
done
python -m evaluation.aggregate_seeds results/test/b0-{42,43,44}.json --out results/test/summary.json
python -m evaluation.verify_onnx --checkpoint results/b0-42.pt --onnx results/b0.onnx --data "$D" --split val --count 224
pip install matplotlib==3.10.8
python -m evaluation.full_figure
```

Για επανυπολογισμό στα ήδη αρχειοθετημένα αποτελέσματα χρησιμοποιήστε `python -m pytest -q tests/test_pilot_summary.py`. Η εντολή full_figure διαβάζει τα αρχειοθετημένα JSON. Για νέα εκτέλεση καλέστε τη συνάρτηση figure με τον φάκελο των νέων αποτελεσμάτων. Η τοπική λήψη συνεχίστηκε μετά από διακοπή με παράλληλες αιτήσεις στα ίδια πρωτότυπα και έλεγχο των blob SHA. Οι εντολές του αποθετηρίου αναπαράγουν το ίδιο πρωτόκολλο από κενό φάκελο.

Η ενσωμάτωση του main 34c4c83 διατηρεί τα προφίλ standard (640 × 480) και ci_lowres (320 × 240). Το απευθείας διαγνωστικό scripts/semantic_navigation_check.sh επιλέγει ci_lowres εκτός αν δοθεί HERMES_RGBD_PROFILE. Ο δρομέας ζευγαρωμένων συγκρίσεων επιβάλλει standard και στις δύο συνθήκες. Η αποθηκευμένη ανάλυση εισόδου του εκπαιδευμένου μοντέλου είναι ανεξάρτητη από την ανάλυση αισθητήρα.
