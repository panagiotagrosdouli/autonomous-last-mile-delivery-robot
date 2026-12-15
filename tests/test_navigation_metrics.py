from evaluation.navigation_metrics import summarize
def test_summary():
    row=dict(mode='geometry',success='1',collisions='0',interventions='0',distance_m='4',duration_s='10',min_clearance_m='.7')
    assert summarize([row])['geometry']['success_rate']==1
