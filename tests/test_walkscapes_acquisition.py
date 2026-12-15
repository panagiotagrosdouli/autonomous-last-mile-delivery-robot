import hashlib,io
from urllib.error import HTTPError
import pytest
from scripts import download_walkscapes as d

def test_token_only_api(monkeypatch):
    monkeypatch.setenv('GITHUB_TOKEN','test-placeholder')
    seen=[]
    def request(req,timeout):
        seen.append((req.full_url,req.get_header('Authorization')))
        return io.BytesIO(b'body')
    monkeypatch.setattr(d,'urlopen',request)
    assert d.fetch('https://api.github.com/repos/example/repo')==b'body'
    assert d.fetch('https://raw.githubusercontent.com/example/repo/main/a.png')==b'body'
    assert seen[0][1]=='Bearer test-placeholder'
    assert seen[1][1] is None

@pytest.mark.parametrize('code',[401,403,429])
def test_auth_and_rate_limit_no_retry(monkeypatch,code):
    calls=[]
    def request(req,timeout):
        calls.append(req.full_url)
        raise HTTPError(req.full_url,code,'limited',None,None)
    monkeypatch.setattr(d,'urlopen',request)
    with pytest.raises(RuntimeError,match=str(code)):
        d.fetch('https://api.github.com/repos/example/repo')
    assert len(calls)==1

def test_transient_server_retry(monkeypatch):
    calls=[]
    def request(req,timeout):
        calls.append(req.full_url)
        if len(calls)==1:raise HTTPError(req.full_url,503,'unavailable',None,None)
        return io.BytesIO(b'ok')
    monkeypatch.setattr(d,'urlopen',request)
    monkeypatch.setattr(d.time,'sleep',lambda _:None)
    assert d.fetch('https://api.github.com/repos/example/repo')==b'ok'
    assert len(calls)==2

def test_blob_integrity(monkeypatch):
    data=b'example image bytes'
    monkeypatch.setattr(d,'fetch',lambda _:data)
    digest=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    assert d.blob('a.png',{'a.png':{'sha':digest}},d.REV)==data
    with pytest.raises(ValueError,match='Git blob mismatch'):
        d.blob('a.png',{'a.png':{'sha':'0'*40}},d.REV)
