import pytest
from recruitai.services.baseline import ranking_metrics


def test_proposal_ranking_protocol():
    assert ranking_metrics([3,2,1,0,0])['precision@5']==0.4
    for labels in ([3,2], [4,2,1,0,0], [2.5,2,1,0,0], [True,2,1,0,0]):
        with pytest.raises(ValueError): ranking_metrics(labels)


def test_fixed_development_baseline():
    from recruitai.services.baseline import research_baseline
    groups=[{'jd':'Python','candidates':[{'id':str(i),'text':t,'label':label} for i,(t,label) in enumerate([('Python',3),('SQL',1),('Flask',2),('Java',0),('Ruby',0)])]}]
    result=research_baseline(['Python Flask','SQL Java Ruby'],groups)
    assert result['ranking']['precision@5']==0.4
    assert result['fit_scope']=='development_corpus'
    assert result['groups'][0]['candidate_ids'][0]=='0'
    with pytest.raises(ValueError): research_baseline([],groups)
