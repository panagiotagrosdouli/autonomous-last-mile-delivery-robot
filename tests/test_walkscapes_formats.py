from scripts.download_walkscapes import select_images
import pytest

def entries(names):
    d={}
    for name in names:
        stem=name.rsplit('.',1)[0]
        d['dataset/imgs/train/'+name]={}
        d['dataset/masks/train/'+stem+'_mask.png']={}
    return d

def test_full_includes_jpeg():
    d=entries(['a.png','b.jpg','c.jpeg'])
    assert select_images(d,'train')==['dataset/imgs/train/a.png']
    assert len(select_images(d,'train','all'))==3
    assert select_images(d,'train','all')==select_images(d,'train','all')

def test_duplicate_stem():
    with pytest.raises(ValueError):select_images(entries(['a.png','a.jpg']),'train','all')

def test_missing_mask():
    with pytest.raises(ValueError):select_images({'dataset/imgs/train/a.jpg':{}},'train','all')
