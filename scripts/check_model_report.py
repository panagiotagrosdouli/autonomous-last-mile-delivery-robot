"""Bind a simulation experiment to an evaluated checkpoint, without certifying it."""
import argparse
import json
import math
from pathlib import Path
from training.provenance import sha256_file


def check(path, report):
    digest = sha256_file(path)
    validation = report['training_provenance']['val']
    score = report['miou_gt_present']
    if (report['evaluation_split'] != 'val' or report['checkpoint_sha256'] != digest
            or report['evaluation_content_sha256'] != validation['sha256']
            or report['images'] != validation['images'] or report['images'] < 1
            or not math.isfinite(score) or not 0 <= score <= 1):
        raise ValueError('Validation report does not match checkpoint and split')
    return {'model': report['model'], 'checkpoint_sha256': digest,
            'validation': validation, 'validation_miou_gt_present': score}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('checkpoint')
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.checkpoint, json.loads(args.report.read_text())), indent=2))
