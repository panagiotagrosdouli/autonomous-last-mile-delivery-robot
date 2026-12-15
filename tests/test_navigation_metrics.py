from evaluation.navigation_metrics import summarize
def test_summary():
    row=dict(mode='geometry',success='1',collisions='0',interventions='0',distance_m='4',duration_s='10',min_clearance_m='.7')
    assert summarize([row])['geometry']['success_rate']==1


def test_matched_schedule():
    import pytest
    from scripts.paired_navigation import schedule
    assert schedule([42, 43]) == [(42,'geometry'),(42,'semantic'),(43,'semantic'),(43,'geometry')]
    with pytest.raises(ValueError):
        schedule([1,1])


def test_district_fixture():
    from scripts.urban_fixture import build, BASE, ET
    import pytest
    tree = build()
    assert ET.tostring(tree.getroot()) == ET.tostring(ET.parse(BASE.with_name('district.sdf')).getroot())
    assert len(build(density=0).findall('world/model'))+3 == len(tree.findall('world/model'))
    with pytest.raises(ValueError):
        build(light=float('nan'))
