from backend.engine import run,POLICIES
import pytest
@pytest.mark.parametrize('domain',POLICIES)
def test_clean(domain):
    p=POLICIES[domain]; docs=[{'name':k,'text':'document_type: '+k+'\n'+'\n'.join(f+': demo' for f in p['fields'])} for k in p['required']]
    assert run(domain,docs)['issues']==[]
def test_missing():
    assert run('accounting',[])['issues']
def test_conflict():
    docs=[{'name':k,'text':f'document_type: {k}\nvendor_id: V1\namount: {i}'} for i,k in enumerate(['invoice','purchase order'])]
    assert 'Conflicting amount' in run('accounting',docs)['issues']

def test_branch():
    r=run('accounting',[])
    assert 'Draft remediation' in [x['stage'] for x in r['trace']]
    assert r['status']=='pending_review'
    assert all('source' in x and 'score' in x for x in r['evidence'])
