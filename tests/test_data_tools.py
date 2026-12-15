import numpy as np
from scripts.prepare_labels import convert
from scripts.split_sessions import split
def test_mapping():
    assert convert(np.array([[0,1,7]]),{'0':'road','1':'crosswalk'}).tolist()==[[0,5,255]]
def test_groups():
    rows=[dict(session=str(i//2),image=str(i),mask=str(i)) for i in range(20)]
    parts=split(rows,42)
    sets=[{r['session'] for r in part} for part in parts.values()]
    assert not any(a&b for i,a in enumerate(sets) for b in sets[i+1:])
    assert sum(map(len,parts.values()))==20
