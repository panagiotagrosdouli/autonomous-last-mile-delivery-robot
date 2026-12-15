# HERMES · Πίνακας απαιτήσεων και τεκμηρίων

Έλεγχος 15 Δεκεμβρίου 2026. Η κατάσταση περιγράφει αποκλειστικά τη συγκεκριμένη απαίτηση. Το [ιστορικό αποδοχής](acceptance_matrix.md) διατηρείται για ιχνηλασιμότητα. Το συνολικό κριτήριο ολοκλήρωσης παραμένει ανοικτό.

## Ταυτότητες πειραμάτων

- **Α** · Κώδικας εκπαίδευσης eecb20eb758598f02fa5a510c414c344f9e6ea69, [αρχείο 18 δοκιμών](../experiments/results/validation18/summary.json) στο a304c934cde6e214a61c64eae9b97876a3b30e56. CPU Python 3.12.16, Torch 2.6.0+cpu, 2 νήματα, 128 × 256, seeds 42–44. Οι προεκπαιδευμένες πηγές δεν ήταν κλειδωμένες σε revision. Χρησιμοποιήστε τα hashes των τελικών checkpoints για έλεγχο ταυτότητας.
- **Β** · [Πρωτόκολλο και επικύρωση](../experiments/results/full_cpu/protocol.md) στο 78f5cf5f585fd78e58f21f5b610e317d11ee1401, [δοκιμή](../experiments/results/full_cpu/test/summary.json) στο c5bc4b4c0125a1129a44c45af524e10a77755357. Ίδια CPU διαμόρφωση, μία εποχή, batch 4. Οι παράλληλες εκτελέσεις επηρεάζουν τις χρονικές μετρήσεις.
- **Γ** · [Εκτέλεση 49526390329](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49526390329), commit 26111a7b13363e9fc3de06a6ed560568fe511088, [artifact 16874296609](../experiments/results/trained_ros_success.json). Jazzy CPU, B0 192 × 320, 8 εποχές, seed 42. Άλλο checkpoint από το Β.
- **Δ** · Έλεγχοι και [αποκωδικοποίηση Hunter](../experiments/results/hunter_decoded_headers.json) στο c5bc4b4c0125a1129a44c45af524e10a77755357. Python 3.12.16, rosbags 0.11.11, CDR και SQLite. [Εντολές](reproduce_el.md).
- **Ε** · [Γεωμετρική δοκιμή](../experiments/results/nav2_strict_chain_success.json) στο ee91710823e94873e347c059328070a13478afa6, run 49516606367. Αφορά μόνο τον συγκεκριμένο στόχο.

## Έλεγχοι

| Απαίτηση | Κατάσταση | Παρατήρηση και όριο |
|---|---|---|
| Έλεγχος αποθετηρίου και παλαιών αποτελεσμάτων | PARTIALLY VERIFIED | Αρχικό main d3c64f3, ενσωμάτωση 536a7bb και 34c4c83, έλεγχος δέντρου Git και επανυπολογισμός πέντε αναφορών. Δεν ελέγχθηκε κάθε διαδρομή εκτέλεσης. |
| Δοκιμές Python, XML και YAML | VERIFIED | Commit 040650f5b98f63ad5def3d04c9a93b53e3555235, 99 επιτυχίες, 3 επιτυχή subtests και 1 παράλειψη ROS με PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests. Επιτυχής validate_structure.py και συντακτικός έλεγχος. |
| Περιβάλλον και Docker | IMPLEMENTED | Κύριες εκδόσεις CPU καταγεγραμμένες. Εκκρεμεί Docker build και κλείδωμα μεταβατικών εξαρτήσεων. |
| WalkScapes PNG/JPEG, επίσημα splits | VERIFIED | Β, [κατανομή κλάσεων](../experiments/results/full_cpu/coverage.json), 1057/224/222 ζεύγη, 1031 JPEG. Καμία ταυτόσημη εικόνα RGB μεταξύ splits. |
| Cityscapes, Mapillary, IDD, Sidewalk και ίδιο υλικό | PARTIALLY VERIFIED | Μετατροπείς και δοκιμές αντιστοίχισης. Λείπουν ισότιμη αξιολόγηση και ανεξάρτητες λήψεις ρομπότ. |
| Επέκταση 13 σε 16 IDs | IMPLEMENTED | Προαιρετική εισαγωγή Cityscapes και ελεγμένη επαναφορά. Εκπαίδευση 16 εξόδων εκκρεμεί. |
| Διακριτό αυτοκίνητο, φανάρι, κράσπεδο, ποδήλατο, κτίριο | BLOCKED | Απαιτούνται ξεχωριστές ανθρώπινες ετικέτες. Η υποστήριξη του car αφορά συγχωνευμένα οχήματα. |
| B0/B2/B3, DeepLabV3+, LR-ASPP, PIDNet-S | VERIFIED | Α, 6 × 3 πραγματικές δοκιμές, 24/8 train/val. B0 mIoU 16,76%, B2 IoU πεζών 17,85%. |
| B0 σε πλήρες σύνολο, μία εποχή CPU | VERIFIED | Β, 3 × 1057 train, 224 val, 222 test. Μέση test mIoU 49,63%, SD 0,86 μονάδες. |
| 512 × 1024, 100 εποχές, AMP και GPU | BLOCKED | Δεν διατίθεται CUDA. Υπάρχει scripts/research_gpu.sh με πρόωρη διακοπή. |
| BiSeNetV2, RTFormer, SegNeXt | NOT IMPLEMENTED | Εκκρεμούν επαλήθευση υλοποιήσεων και συμβατών βαρών. |
| Focal loss, boundary loss, domain adaptation, αυτόματη αναζήτηση | NOT IMPLEMENTED | Η παρούσα σύγκριση καλύπτει CE, Dice και επιλεγμένες στρατηγικές εξισορρόπησης. |
| Ανάλυση σφαλμάτων και δειγματοληψία | PARTIALLY VERIFIED | Β, αναφορές ανά εικόνα, διακύμανση, bootstrap και πίνακες. Δεν υπάρχουν ανεξάρτητες ετικέτες φωτισμού ή συνωστισμού. |
| Ανίχνευση, παρακολούθηση, βάθος | PARTIALLY VERIFIED | SSD, greedy IoU, αξονική ταχύτητα και χρόνος προσέγγισης. Εκκρεμούν πραγματικές τροχιές και βαθμονομημένη αξιολόγηση. |
| Σηματοδότης και διάβαση | PARTIALLY VERIFIED | Δοκιμές συμβουλευτικής πολιτικής. Η έξοδος δεν δίνει εντολή κίνησης. |
| ROS build τρέχοντος κώδικα | BLOCKED | Απουσία τοπικού Jazzy. [CI](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49532796934) σε ουρά κατά τον έλεγχο. |
| Replay πραγματικών εικόνων και εκπαιδευμένο checkpoint | VERIFIED | Γ, 32/32 μάσκες, 2 retries, 0 unmatched, p95 συνολικά 4584,55 ms. |
| Ζωντανή αλυσίδα αισθητήρων Gazebo | PARTIALLY VERIFIED | Γ, ελήφθησαν mask, confidence, overlay, cloud και grid. Παρατηρήθηκαν απώλειες κατά τον έλεγχο κεφαλίδων. |
| SLAM, αποθήκευση χάρτη, EKF | PARTIALLY VERIFIED | [Χάρτης 463 × 45](../experiments/results/slam_ekf_motion_verified.json). Χρειάζεται επαναφόρτωση, έλεγχος TF και ανεξάρτητη τροχιά. |
| ATE, RPE, ολίσθηση και προσανατολισμός | IMPLEMENTED | Δοκιμές SE(2) με αναλυτικά παραδείγματα. Δεν μετρήθηκε σφάλμα πραγματικού εντοπισμού. |
| Στατική γεωμετρική πλοήγηση | VERIFIED | Ε, 1,728 m σε 9,56 s, ελάχιστη ακατέργαστη απόσταση LiDAR 1,90 m. Χωρίς μετρητή επαφών. |
| Σημασιολογική πλοήγηση | FAILED | [Timeout 120 s](../experiments/results/semantic_navigation_timeout.json) και [αποτυχία νεότερου ελέγχου](../experiments/results/semantic_preflight_failure.json), 12/14 πρόσφατα μηνύματα. |
| Επαναλήψεις δύο τρόπων πλοήγησης | IMPLEMENTED | Seeded runner με εναλλαγή σειράς. Εκκρεμούν έγκυρα ζεύγη αποτελεσμάτων. |
| Συγκριτική αξιολόγηση σχεδιαστών, δυναμικοί πεζοί και επαφές | NOT IMPLEMENTED | Δεν υπάρχει αποδεκτή μελέτη δυναμικής αποφυγής ή ανεξάρτητος μετρητής συγκρούσεων. |
| Παράδοση και επιστροφή | FAILED | [Αποτυχία εκκίνησης](../experiments/results/mission_startup_failure.json). Η διόρθωση goal_handle χρειάζεται [επανάληψη](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49532797003). |
| Χειριστής και ακύρωση εν κινήσει | IMPLEMENTED | Ξεχωριστή διαδικασία HANDOFF και cancel. Εκκρεμεί μέτρηση σε κίνηση. |
| Πλήρες σύνολο 15 καταστάσεων | NOT IMPLEMENTED | Ενεργές έξι καταστάσεις. Ανάκτηση Nav2 και διακριτή φόρτιση δεν παρακολουθούνται ως πλήρεις καταστάσεις επόπτη. |
| Χαμηλή μπαταρία, άκυρα δεδομένα, χρονικά όρια και διακοπή | PARTIALLY VERIFIED | Τοπικές δοκιμές και ιστορική προσομοίωση. Εκκρεμούν ενεργή επιστροφή χαμηλής μπαταρίας, παγωμένο ρολόι και χρόνος απόκρισης νέου κώδικα. |
| ONNX σε πραγματικές εικόνες | VERIFIED | Β, [224/224 εικόνες](../experiments/results/full_cpu/onnx_val.json), ταυτόσημο argmax και μέγιστο σφάλμα 4,58 × 10⁻⁵. |
| Jetson, TensorRT, FP16, INT8 και ενέργεια | BLOCKED | Απουσία συσκευής και μετρητή ισχύος. Η βαθμονόμηση INT8 δεν υλοποιήθηκε. |
| Hunter UGV | VERIFIED | Δ, 207.345 αποκωδικοποιημένα μηνύματα από επτά κανάλια, 39 GNSS fixes, 0 φθίνουσες χρονικές σημάνσεις ανά κανάλι. |
| Πολυτροπικό rosbag Gazebo | BLOCKED | Η [εκτέλεση 49522656737](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49522656737) ακυρώθηκε κατά τη μεταφόρτωση. Απαιτείται ανακτήσιμο τεκμήριο. |
| Πίνακας χειριστή | IMPLEMENTED | Τοπικό UI με διακοπή και σήμανση απουσίας δεδομένων. Εκκρεμούν οπτική δοκιμή ROS, χρήση CPU/GPU και πλήρη χειριστήρια. |
| Μηχανολογική μελέτη | PARTIALLY VERIFIED | CAD, σχέδιο, BOM, ροπή και στατική ευστάθεια. Εκτιμήσεις με παραδοχές. |
| Κατασκευή και ανεξάρτητη φυσική ασφάλεια | BLOCKED | Δεν υπάρχει διαθέσιμο ελεγμένο φυσικό πρωτότυπο. |
| Ελληνική έκθεση και παρουσίαση | IMPLEMENTED | [Έκθεση](thesis_el.md) και [δομή παρουσίασης](defense_el.md), με σαφή διάκριση ανοικτών δοκιμών. |
| Ενιαία αποστολή με επικυρωμένο μοντέλο | BLOCKED | [Συνδυασμένο workflow](../.github/workflows/trained-model-ros.yml). Χρειάζεται συνδυασμός έγκυρης αντίληψης, κίνησης, άφιξης, παραλαβής, επιστροφής και στάσης στην ίδια εκτέλεση. |

## Τελευταία ενσωμάτωση

Στο commit 040650f5b98f63ad5def3d04c9a93b53e3555235 ενσωματώθηκαν η διάγνωση εκκίνησης του επόπτη και το προφίλ χαμηλής ανάλυσης του main. Οι τρέχουσες εκτελέσεις [πλοήγησης](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49532796939), [αποστολής](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49532797003) και [συγκριτικής μήτρας](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49532796907) βρίσκονταν σε ουρά κατά την τελευταία επιθεώρηση. Οι προηγούμενες ακυρωμένες εκτελέσεις δεν υπολογίζονται ως επιτυχίες. Ο [σχεδιασμός υλικού](../hardware/concept_el.md) αποτελεί προαιρετική μελέτη, χωριστή από την αποδοχή της προσομοίωσης.
