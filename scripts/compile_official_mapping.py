"""Check source taxonomy identities before emitting integer label mappings."""
import argparse
import json
from pathlib import Path
from training.labels import CLASSES

ROOT = Path(__file__).resolve().parents[1] / "datasets"

def compile_vistas(config, mapping):
    labels = [x["name"] for x in config["labels"]]
    if len(labels) != 66 or len(set(labels)) != 66 or set(labels) != set(mapping):
        raise ValueError("Expected complete Mapillary Vistas v1.2 taxonomy (66 named classes)")
    if any(v not in (*CLASSES, "ignore") for v in mapping.values()):
        raise ValueError("Invalid target taxonomy")
    return {str(i): mapping[name] for i,name in enumerate(labels)} | {"255":"ignore"}

def compile_idd(id2name, taxonomy, mapping):
    expected = {str(x["id"]): x["name"] for x in taxonomy["labels"]}
    if taxonomy["id_type"] != "id" or id2name != expected or set(mapping) != set(expected) | {"255"}:
        raise ValueError("Expected exact IDD original raw-ID label dictionary, not level3Id or trainId")
    if any(v not in (*CLASSES, "ignore") for v in mapping.values()):
        raise ValueError("Invalid target taxonomy")
    return mapping

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--domain",choices=("mapillary","idd"),required=True)
    p.add_argument("--config",required=True,help="Official Vistas config or raw IDD id-to-name JSON exported from official helpers")
    p.add_argument("--out",required=True)
    a=p.parse_args()
    config=json.loads(Path(a.config).read_text())
    if a.domain=="mapillary":
        mapping=compile_vistas(config,json.loads((ROOT/"mapillary_v12_mapping.json").read_text()))
    else:
        mapping=compile_idd(config,json.loads((ROOT/"idd_raw_taxonomy.json").read_text()),json.loads((ROOT/"idd_raw_mapping.json").read_text()))
    out=Path(a.out)
    with out.open("x") as fp:
        json.dump(mapping,fp,indent=2)
        fp.write("\n")

if __name__=="__main__":
    main()
