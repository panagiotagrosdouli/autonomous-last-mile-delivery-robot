from scripts.mission_odometry import OdometryEvidence


def test_single_and_stale_sample_not_stationary():
    e=OdometryEvidence()
    e.observe(1,0.,(0.,0.),0.,0.)
    assert not e.stationary(.1)
    assert not e.stationary(1.)


def test_stationary_requires_continuous_samples():
    e=OdometryEvidence()
    for i in range(4):
        assert e.observe(i+1,i*.2,(0.,0.),0.,0.)
    assert e.stationary(.7)
    assert not e.stationary(1.2)


def test_duplicate_and_nonfinite_rejected():
    e=OdometryEvidence()
    assert e.observe(1,0.,(0.,0.),0.,0.)
    assert not e.observe(1,.1,(1.,0.),0.,0.)
    assert not e.observe(2,.2,(float('nan'),0.),0.,0.)
    assert e.invalid==2 and e.travel==0.


def test_gap_resets_dwell_and_does_not_infer_distance():
    e=OdometryEvidence()
    for i in range(4):
        e.observe(i+1,i*.2,(0.,0.),0.,0.)
    assert e.stationary(.7)
    e.observe(5,2.,(2.,0.),0.,0.)
    assert e.gaps==1 and e.travel==0.
    assert not e.stationary(2.)


def test_motion_resets_stationarity_and_measures_distance():
    e=OdometryEvidence()
    for i in range(4):
        e.observe(i+1,i*.2,(0.,0.),0.,0.)
    e.observe(5,.8,(.3,.4),.1,0.)
    assert e.travel==.5 and not e.stationary(.8)
    e.observe(6,1.,(.3,.4),0.,.1)
    assert not e.stationary(1.)
