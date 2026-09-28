import math
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def similarity(cv,jd):
    if not cv.strip() or not jd.strip(): return 0.0
    try:
        matrix=TfidfVectorizer(ngram_range=(1,2),strip_accents='unicode').fit_transform([cv,jd])
    except ValueError: return 0.0
    return float(cosine_similarity(matrix[0],matrix[1])[0,0])


def extraction_metrics(expected,predicted):
    expected={v.strip().casefold() for v in expected}; predicted={v.strip().casefold() for v in predicted}
    correct=len(expected & predicted)
    precision=correct/len(predicted) if predicted else 0.0
    recall=correct/len(expected) if expected else 0.0
    return {'precision':precision,'recall':recall,'f1':2*precision*recall/(precision+recall) if precision+recall else 0.0}


def ranking_metrics(relevance,k=5):
    if k!=5 or len(relevance)<5 or any(type(v) is not int or not 0<=v<=3 for v in relevance): raise ValueError('Nhãn phải là số nguyên 0–3; mỗi nhóm cần ít nhất 5 hồ sơ; k=5.')
    def dcg(values): return sum((2**v-1)/math.log2(i+2) for i,v in enumerate(values[:k]))
    ideal=dcg(sorted(relevance,reverse=True))
    return {f'ndcg@{k}':dcg(relevance)/ideal if ideal else 0.0,f'precision@{k}':sum(v>=2 for v in relevance[:k])/k}


def research_baseline(development_corpus, groups):
    if not isinstance(development_corpus,list) or not development_corpus or any(not isinstance(t,str) or not t.strip() for t in development_corpus):
        raise ValueError('Cần corpus phát triển cố định, không fit trên cặp kiểm thử.')
    if not isinstance(groups,list) or not groups: raise ValueError('Cần nhóm JD kiểm thử.')
    vectorizer=TfidfVectorizer(ngram_range=(1,2),strip_accents='unicode').fit(development_corpus)
    results=[]
    for group in groups:
        candidates=group['candidates']
        ranking_metrics([c['label'] for c in candidates])
        ids=[c['id'] for c in candidates]
        if any(not isinstance(i,str) or not i for i in ids) or len(set(ids))!=len(ids): raise ValueError('Mã ứng viên phải duy nhất trong nhóm.')
        matrix=vectorizer.transform([group['jd']]+[c['text'] for c in candidates])
        values=cosine_similarity(matrix[1:],matrix[0]).ravel()
        order=sorted(range(len(candidates)),key=lambda i:(-float(values[i]),ids[i]))
        results.append({'candidate_ids':[ids[i] for i in order], 'metrics':ranking_metrics([candidates[i]['label'] for i in order])})
    return {'fit_scope':'development_corpus','tie_rule':'candidate_id ascending','development_documents':len(development_corpus),'groups':results,'ranking':{k:sum(r['metrics'][k] for r in results)/len(results) for k in ('ndcg@5','precision@5')}}


def evaluate(dataset):
    if not isinstance(dataset,dict) or not dataset.get('extraction') or not dataset.get('ranking'): raise ValueError('Chưa có tập gán nhãn đầy đủ; chưa đánh giá thực nghiệm.')
    extractions=[extraction_metrics(row['expected'],row['predicted']) for row in dataset['extraction']]
    rankings=[ranking_metrics(row['relevance']) for row in dataset['ranking']]
    return {'extraction':{key:sum(row[key] for row in extractions)/len(extractions) for key in extractions[0]},'ranking':{key:sum(row[key] for row in rankings)/len(rankings) for key in rankings[0]},'extraction_samples':len(extractions),'ranking_queries':len(rankings),'aggregation':'macro'}
