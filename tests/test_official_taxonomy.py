import json
import unittest
from scripts.compile_official_mapping import ROOT,compile_vistas,compile_idd

class TaxonomyTests(unittest.TestCase):
    def test_mapillary_explicit_names_and_ids(self):
        names=json.loads((ROOT/"mapillary_v12_mapping.json").read_text())
        result=compile_vistas({"labels":[{"name":x} for x in names]},names)
        self.assertEqual(len(result),67)
        self.assertEqual(result["13"],"road")
        self.assertEqual(result["15"],"sidewalk")
        self.assertEqual(result["19"],"person")
        self.assertEqual(result["48"],"traffic_light")
        self.assertEqual(result["65"],"ignore")
        with self.assertRaises(ValueError):
            compile_vistas({"labels":[{"name":"unknown"}]},names)
    def test_idd_raw_id_not_level3(self):
        taxonomy=json.loads((ROOT/"idd_raw_taxonomy.json").read_text())
        mapping=json.loads((ROOT/"idd_raw_mapping.json").read_text())
        names={str(x["id"]):x["name"] for x in taxonomy["labels"]}
        result=compile_idd(names,taxonomy,mapping)
        self.assertEqual(result["3"],"sidewalk")
        self.assertEqual(result["6"],"person")
        self.assertEqual(result["25"],"traffic_light")
        with self.assertRaises(ValueError):
            compile_idd({"0":"road","2":"sidewalk","4":"person"},taxonomy,mapping)

if __name__=="__main__":
    unittest.main()
