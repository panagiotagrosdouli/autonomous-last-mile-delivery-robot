import zipfile
import pytest
from scripts.download_malaga_bag import extract_checked

def test_bag_layout(tmp_path):
    p=tmp_path/'ok.zip'
    with zipfile.ZipFile(p,'w') as z:
        z.writestr('sequence/metadata.yaml','metadata')
        z.writestr('sequence/sequence_0.db3','test fixture, not sensor data')
    assert extract_checked(p,tmp_path/'out').name=='sequence'

def test_zip_traversal(tmp_path):
    p=tmp_path/'bad.zip'
    with zipfile.ZipFile(p,'w') as z:z.writestr('../outside','bad')
    with pytest.raises(ValueError,match='Unsafe archive'):extract_checked(p,tmp_path/'out')
    assert not (tmp_path/'outside').exists()
