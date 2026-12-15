# Αντιστοίχιση taxonomies για Mapillary Vistas και IDD

Οι πίνακες αντιστοίχισης καλύπτουν 66 ονομαστικές κατηγορίες Vistas v1.2 και 40 αρχικά IDs (μαζί με void/ignored) του επίσημου AutoNUE helper. Πηγές: [Datumaro v1.2 ordered category definitions](https://open-edge-platform.github.io/datumaro/stable/_modules/datumaro/plugins/data_formats/mapillary_vistas/format.html), [AutoNUE raw labels](https://github.com/AutoNUE/public-code/blob/master/helpers/anue_labels.py), [IDD official benchmark](https://idd.insaan.iiit.ac.in/evaluation/autonue21/). Ο IDD πίνακας χρησιμοποιεί raw id, όχι level3Id (26 classes). Δεν παρουσιάζεται ως αποτέλεσμα του επίσημου benchmark.

Η κοινή taxonomy HERMES είναι ερευνητική επιλογή: person περιλαμβάνει riders, car συγχωνεύει οχήματα, bicycle περιλαμβάνει motorcycle όπως στο Cityscapes mapping, terrain συγχωνεύεται με vegetation στο Vistas. Crosswalk και curb διατηρούνται όταν υπάρχει ξεχωριστή ετικέτα. Οι αμφίσημες μη-void κατηγορίες αντιστοιχίζονται σε other ώστε να παραμένουν πιθανές πηγές false positives, ενώ source void και IDD ignoreInEval κατηγορίες αγνοούνται. Δεν θεωρείται τέλεια ισοδυναμία των διαφορετικών ορισμών. Δεν εκτιμάται πραγματική βατότητα από μάσκα.

## Mapillary
Μετά τη νόμιμη απόκτηση του Vistas v1.2, χρησιμοποιείται το πραγματικό config του αρχείου:
```bash
python -m scripts.compile_official_mapping --domain mapillary --config /data/raw/vistas/config_v1.2.json --out /tmp/mapillary-index/mapping.json
```
Το /tmp/mapillary-index δημιουργείται πρώτα από index_official_domains. Ο compiler ελέγχει πλήρη ταυτότητα ονομάτων και παράγει IDs με τη σειρά του συγκεκριμένου config. Εναλλακτικά χρησιμοποιείται το named mapping με prepare_mapillary.py.

## IDD
Με το επίσημο AutoNUE/public-code, εκτελέστε τον converter με `--id-type id`, όχι το προεπιλεγμένο level3Id. Επιβεβαιώστε την κατάληξη των αρχείων (ο επίσημος converter δημιουργεί _labelids.png). Εξαγάγετε το JSON από το επίσημο helper, π.χ. από το checkout του AutoNUE:
```bash
python -c 'from helpers.anue_labels import labels; import json; print(json.dumps({str(x.id):x.name for x in labels}))' > /tmp/idd_raw_id2name.json
```
Από το HERMES:
```bash
python -m scripts.index_official_domains --domain idd --root /data/raw/idd --idd-mask-suffix _gtFine_labelids.png --out /tmp/idd-index
python -m scripts.compile_official_mapping --domain idd --config /tmp/idd_raw_id2name.json --out /tmp/idd-index/mapping.json
```
Ο compiler απορρίπτει mismatched IDs/names. Στη συνέχεια χρησιμοποιήστε prepare_domain_pairs και ελέγξτε την κάλυψη ανά κλάση, provenance και τις ακριβείς διαστάσεις των πραγματικών masks. Τα scripts και tests δεν υποκαθιστούν την εκτέλεση με το επίσημο dataset.
