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
    if not relevance or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=5 for v in relevance): raise ValueError('Nhãn relevance phải là số hữu hạn từ 0 đến 5.')
    def dcg(values): return sum((2**v-1)/math.log2(i+2) for i,v in enumerate(values[:k]))
    ideal=dcg(sorted(relevance,reverse=True))
    return {f'ndcg@{k}':dcg(relevance)/ideal if ideal else 0.0,f'precision@{k}':sum(v>0 for v in relevance[:k])/k}


def evaluate(dataset):
    if not isinstance(dataset,dict) or not dataset.get('extraction') or not dataset.get('ranking'): raise ValueError('Chưa có tập gán nhãn đầy đủ; chưa đánh giá thực nghiệm.')
    extractions=[extraction_metrics(row['expected'],row['predicted']) for row in dataset['extraction']]
    rankings=[ranking_metrics(row['relevance']) for row in dataset['ranking']]
    return {'extraction':{key:sum(row[key] for row in extractions)/len(extractions) for key in extractions[0]},'ranking':{key:sum(row[key] for row in rankings)/len(rankings) for key in rankings[0]},'extraction_samples':len(extractions),'ranking_queries':len(rankings),'aggregation':'macro'}
