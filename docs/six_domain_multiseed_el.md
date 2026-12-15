# HERMES — Επαναλήψεις έξι domains με ανεξάρτητα seeds

Το εργαλείο `evaluation.aggregate_domain_seeds` συγκεντρώνει αποκλειστικά πλήρη reports του `evaluation.six_domains`. Δεν εκπαιδεύει μοντέλα και δεν δημιουργεί νέα πειραματικά δεδομένα.

## Αναπαραγωγή

Με ήδη αποκτημένα, επεξεργασμένα και ελεγμένα δεδομένα των έξι συλλογών και τρία πραγματικά checkpoints WalkScapes (ίδιες υπερπαράμετροι, διαφορετικοί seeds):

```bash
for seed in 42 43 44; do
  python -m evaluation.six_domains --root /data/hermes \
    --checkpoint /models/hermes-$seed.pt --out /results/six-$seed
done
python -m evaluation.aggregate_domain_seeds \
  /results/six-42 /results/six-43 /results/six-44 \
  --out /results/six-multiseed.json
```

Για κάθε domain αναφέρονται οι ανά-seed τιμές, ο μέσος όρος και η δειγματική τυπική απόκλιση του κοινού mIoU (road, sidewalk, person), IoU ανά κοινή κατηγορία και person recall. Η έλλειψη ground-truth support διατηρείται ως null· δεν αφαιρείται σιωπηρά από τον μέσο όρο.

Απορρίπτονται pilots, μη πλήρη domains, διπλά seeds/checkpoints, αλλαγές στη διαμόρφωση εκπαίδευσης, στα splits, στα SHA-256 των evaluation δεδομένων ή source manifests, και ανακολουθίες confusion matrix / κοινών metrics. Τα reports πρέπει να προέρχονται από τον πραγματικό runner· ο aggregator δεν επαληθεύει από μόνος του την αυθεντικότητα των αρχικών εικόνων. Οι έλεγχοι ταυτότητας είναι ακριβή hashes, όχι ανίχνευση near duplicates.

Η sample SD περιγράφει διακύμανση μεταξύ seeds και όχι διάστημα εμπιστοσύνης ανεξάρτητων σκηνών. Η σύγκριση αφορά γενίκευση ενός μοντέλου WalkScapes σε έξι domains, όχι έξι ανεξάρτητες εκπαιδεύσεις. Για πλήρες πείραμα απαιτούνται τα πραγματικά δεδομένα και τα checkpoints. Δεν αναφέρονται αριθμητικά αποτελέσματα πριν από την επιτυχή εκτέλεση.
