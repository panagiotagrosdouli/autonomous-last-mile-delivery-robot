# Συγκεντρωτική αξιολόγηση προσομοίωσης Gazebo

Το νέο [workflow](../.github/workflows/aggregate-gazebo-matrix.yml) διαβάζει τα πραγματικά artifacts από ολοκληρωμένη εκτέλεση thesis-validation. Δεν επανεκπαιδεύει μοντέλα και δεν δημιουργεί συνθετικά αποτελέσματα. Από το Actions επιλέξτε Aggregate observed Gazebo matrix → Run workflow → run_id της ολοκληρωμένης εκτέλεσης.

Έξι προγραμματισμένα cells: geometry/semantic × goal x=1,2,3 m, y=2 m. Κάθε αναφορά ελέγχεται για mode, goal, action status, διαθέσιμα αριθμητικά στοιχεία και, στα semantic trials, SHA-256 του checkpoint. Αποτυχημένες πλοηγήσεις καταγράφονται ως αποτυχίες μόνο εφόσον υπάρχει έγκυρο trial report. Ελλιπή ή μη έγκυρα artifacts διατηρούνται ως άγνωστα. Το summary JSON και CSV αποθηκεύονται ακόμη και όταν το σύνολο είναι ελλιπές.

Η σύγκριση τριών διαφορετικών στόχων είναι exploratory, όχι τρεις επαναλήψεις του ίδιου πειράματος. Διαφορετικά hashes checkpoint αποκλείουν ισχυρισμό ελεγχόμενης σύγκρισης ενός παγιωμένου μοντέλου. Οι μετρικές wall duration και raw LiDAR range δεν ισοδυναμούν με sim time και footprint clearance. Collision count παραμένει null μέχρι να καταγραφεί πραγματικό contact ground truth. Οι unit tests χρησιμοποιούν τεχνητές δομές JSON μόνο για έλεγχο του aggregator, όχι για ερευνητικά αποτελέσματα.

Τοπικά, μετά τη λήψη των πραγματικών artifacts σε χωριστούς καταλόγους:
```bash
python -m evaluation.aggregate_gazebo_matrix --artifacts trial-artifacts --run-id 49528115216 --out matrix-summary
```
