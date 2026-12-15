import pytest
from scripts.trial_checks import arrival, validate_graph, OWNERS


def test_chain():
    graph = {key: sorted(value) for key, value in OWNERS.items()}
    validate_graph(graph)
    validate_graph({**graph, '/cmd_vel_nav': ['controller_server','behavior_server','behavior_server']})
    for topic in OWNERS:
        for nodes in ([], graph[topic]*2, graph[topic]+['rogue']):
            with pytest.raises(ValueError):
                validate_graph({**graph, topic: nodes})


def test_displacement():
    assert arrival((1, 1), (3, 1), 2., True) == 0
    assert arrival((1, 1), (1, 1), 2., False) == 0
    for pose, distance in [((1, 1), 4.), ((-1, 1), 2.), ((3, 1), float('nan')),
                           ((float('nan'), 1), 2.), ((3, 1), .2)]:
        with pytest.raises(ValueError):
            arrival((1, 1), pose, distance, True)


def test_identity(tmp_path):
    from scripts.check_model_report import check, sha256_file
    ck = tmp_path / 'fixture'
    ck.write_bytes(b'one')
    report = dict(model='fixture', checkpoint_sha256=sha256_file(ck), images=1,
                  training_provenance={'val': {'sha256': 'x', 'images': 1}},
                  evaluation_split='val', evaluation_content_sha256='x', miou_gt_present=.2)
    assert check(ck, report)['model'] == 'fixture'
    for field in [dict(evaluation_split='test'), dict(images=2), dict(miou_gt_present=float('nan'))]:
        with pytest.raises(ValueError):
            check(ck, {**report, **field})
    ck.write_bytes(b'two')
    with pytest.raises(ValueError):
        check(ck, report)
