import pytest


def test_baseline_and_metrics():
    from recruitai.services.baseline import similarity, extraction_metrics, ranking_metrics, evaluate
    assert similarity('Python Flask','Python Flask')==pytest.approx(1)
    assert similarity('Python Flask','accounting payroll')==0
    assert similarity('','Python')==0
    assert extraction_metrics(['python','sql'],['python'])=={'precision':1.0,'recall':0.5,'f1':pytest.approx(2/3)}
    assert ranking_metrics([3,2,1,0,0])['ndcg@5']==pytest.approx(1)
    assert ranking_metrics([1,1,1,1,1])['precision@5']==0
    with pytest.raises(ValueError,match='Chưa'): evaluate({})
    result=evaluate({'extraction':[{'expected':['python'],'predicted':['python']}], 'ranking':[{'relevance':[1,0,1,2,3]}]})
    assert result['extraction']['f1']==1
