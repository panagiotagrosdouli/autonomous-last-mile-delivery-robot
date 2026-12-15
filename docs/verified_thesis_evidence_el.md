# Επιβεβαιωμένα πειραματικά αποτελέσματα HERMES

## 1. Πραγματικές εικόνες WalkScapes
Επανυπολογισμός από πέντε αρχειοθετημένους confusion matrices, με ακριβώς το ίδιο manifest 32 test εικόνων. Τα μοντέλα είχαν αξιολογηθεί στο 192×320, CPU, σε προηγούμενες επιτυχείς εκτελέσεις. Η νέα μετρική είναι macro IoU μόνο στις τρεις κοινές κατηγορίες road, sidewalk, person. Η παρούσα πράξη είναι αριθμητικός έλεγχος υπαρχόντων δεδομένων και όχι νέα εκπαίδευση. Δεν είναι ακόμη σύγκριση έξι datasets.

| Μοντέλο | 3-class mIoU | Road IoU | Sidewalk IoU | Person IoU | Person recall |
|---|---:|---:|---:|---:|---:|
| segformer_cityscapes_baseline | 16.33% | 15.12% | 19.72% | 14.15% | 17.31% |
| segformer | 51.01% | 24.95% | 82.23% | 45.84% | 48.55% |
| lraspp | 30.02% | 14.69% | 72.73% | 2.63% | 19.27% |
| deeplabv3plus | 47.81% | 25.09% | 79.64% | 38.71% | 58.92% |
| pidnet | 21.51% | 2.88% | 61.66% | 0.00% | 0.00% |

Αρχεία: [αριθμητικός έλεγχος](../experiments/results/walkscapes_common_class_audit.json), [αρχικό πείραμα](../experiments/results/walkscapes_comparison.md). Τα αποτελέσματα είναι πιλοτικά, ενός seed· δεν επιτρέπεται η επιλογή thresholds ή νέου μοντέλου βάσει του test set και στη συνέχεια παρουσίαση του ίδιου test ως ανεξάρτητης τελικής αξιολόγησης. Η κοινή taxonomy περιλαμβάνει συγχωνεύσεις και δεν είναι ακριβής ισοδυναμία κάθε επιμέρους label.

## 2. Πραγματική καταγραφή φυσικού UGV
[Zenodo 15301791](https://doi.org/10.5281/zenodo.15301791), Francisco Anaya Palacios, Cipriano Galindo, Javier González-Jiménez, CC BY 4.0. Η [εκτέλεση 49521799720](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49521799720) και το job 152462970357 ολοκληρώθηκαν επιτυχώς, με λήψη 1423264230 bytes, έλεγχο checksum και ανάγνωση sqlite3 ROS 2 bag. Καταγράφηκαν 207345 μηνύματα στους επτά επιλεγμένους sensor topics.

| Topic | Μηνύματα | Διάρκεια (s) | Μέση συχνότητα (Hz) | Timestamp regressions |
|---|---:|---:|---:|---:|
| /mti/imu | 86380 | 863.82 | 100.00 | 0 |
| /ouster/imu | 86374 | 863.82 | 99.99 | 0 |
| /ouster/range_image | 8638 | 863.70 | 10.00 | 0 |
| /ouster/signal_image | 8638 | 863.70 | 10.00 | 0 |
| /ouster/reflec_image | 8638 | 863.70 | 10.00 | 0 |
| /ouster/nearir_image | 8638 | 863.70 | 10.00 | 0 |
| /hunter/fix | 39 | 19.00 | 2.00 | 0 |

[Πλήρη JSON αποτελέσματα](../experiments/results/hunter_ugv_recording_verified.json) · [Artifact](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49521799720/artifacts/16868904954). Οι τιμές εξήχθησαν από τα πραγματικά logs του job. Δεν έγινε ανεξάρτητη λήψη του artifact στον παρόντα έλεγχο. Το GNSS έχει μόνο 39 μηνύματα σε 19 s και δεν καλύπτει όλη την καταγραφή IMU ~864 s. Τα Ouster image streams δεν είναι RGB camera ή 3D PointCloud2. Δεν αποδεικνύεται ακρίβεια localization, συγχρονισμός ή λειτουργία του HERMES σε φυσικό hardware. Η καταγραφή δεν ανήκει στα έξι RGB segmentation datasets.

## 3. Επιβεβαιωμένη παλαιότερη προσομοίωση
Οι επιτυχείς geometry-only trials [49516063072](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516063072) και [49516606367](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516606367) παραμένουν η διαθέσιμη απόδειξη πλοήγησης: η δεύτερη καταγράφει 1.72810 m odometry, 9.55562 s wall time και επιτυχείς ελέγχους command chain. Διατηρείται και το αποτυχημένο αρχικό trial. Δεν είναι έξι ανεξάρτητες επαναλήψεις ούτε collision-free απόδειξη. Τα νέα runs δεν έχουν ακόμη επαληθευτεί.

## 4. Εκκρεμότητες πριν την τελική διπλωματική
Πλήρης σύγκριση έξι RGB datasets, ανεξάρτητα repeated seeds και intervals, δοκιμές semantic Nav2 και αποστολή delivery/return, αξιολόγηση collision ground truth και dynamic scenarios. Δεν παρουσιάζονται εκκρεμή runs ως ολοκληρωμένα.
