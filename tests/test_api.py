from fastapi.testclient import TestClient
from backend import main

def test_case(tmp_path,monkeypatch):
    monkeypatch.setattr(main,'DB',str(tmp_path/'test.db')); main.init(); c=TestClient(main.app)
    files=[('files',(k+'.txt',f'document_type: {k}\nvendor_id: V1\namount: 20','text/plain')) for k in ['invoice','purchase order']]
    r=c.post('/api/cases',data={'domain':'accounting'},files=files); assert r.status_code==200,r.text
    d=r.json(); assert not d['issues']; assert c.post('/api/cases/'+d['id']+'/review',json={'decision':'approved'}).status_code==200
    r=c.post('/api/cases',data={'domain':'accounting'},files=files[:1]); assert r.status_code==200
    assert c.post('/api/cases/'+r.json()['id']+'/review',json={'decision':'approved'}).status_code==409
