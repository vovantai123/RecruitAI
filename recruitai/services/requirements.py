"""Versioned per-requirement contract. Evidence checks provenance, not truth."""
import math
from .ai import AIError


def validate_requirements(items):
    if not isinstance(items,list) or len(items)>50: raise ValueError('Tối đa 50 yêu cầu.')
    ids=set()
    for item in items:
        if not isinstance(item,dict) or set(item)!={'id','text','kind','weight','applicable'}: raise ValueError('Cấu trúc yêu cầu không hợp lệ.')
        if not isinstance(item['id'],str) or not item['id'].strip() or len(item['id'])>50 or item['id'] in ids: raise ValueError('Mã yêu cầu phải duy nhất.')
        ids.add(item['id'])
        if not isinstance(item['text'],str) or not item['text'].strip() or len(item['text'])>2000: raise ValueError('Nội dung yêu cầu không hợp lệ.')
        if item['kind'] not in ('mandatory','preferred') or type(item['applicable']) is not bool: raise ValueError('Loại yêu cầu không hợp lệ.')
        w=item['weight']
        if type(w) not in (int,float) or not math.isfinite(w) or not 0<=w<=100: raise ValueError('Trọng số không hợp lệ.')
    if items and not sum(i['weight'] for i in items if i['applicable']): raise ValueError('Cần ít nhất một yêu cầu áp dụng có trọng số dương.')
    return items


def assess_requirements(data,source,requirements):
    validate_requirements(requirements)
    if not isinstance(data,dict) or set(data)!={'requirements'} or not isinstance(data['requirements'],list): raise AIError('Cấu trúc đánh giá yêu cầu không hợp lệ.')
    expected={i['id']:i for i in requirements}; seen=set()
    for item in data['requirements']:
        if not isinstance(item,dict) or set(item)!={'id','state','evidence','reason','jd_evidence'}: raise AIError('Thiếu trường đánh giá.')
        rid=item['id']
        if not isinstance(rid,str) or rid not in expected or rid in seen: raise AIError('Mã yêu cầu không hợp lệ.')
        seen.add(rid)
        if item['state'] not in ('met','not_met','unknown'): raise AIError('Trạng thái không hợp lệ.')
        if not isinstance(item['reason'],str) or not item['reason'].strip() or len(item['reason'])>3000: raise AIError('Thiếu giải thích.')
        ev=item['evidence']; jd=item['jd_evidence']
        if not isinstance(jd,str) or not jd.strip() or jd not in expected[rid]['text']: raise AIError('Bằng chứng JD không hợp lệ.')
        if not isinstance(ev,list) or len(ev)>30 or any(not isinstance(e,str) or not e.strip() or e not in source for e in ev): raise AIError('Bằng chứng CV không hợp lệ.')
        if item['state']!='unknown' and not ev: raise AIError('Thiếu dữ liệu phải là unknown.')
    if seen!=set(expected): raise AIError('Thiếu yêu cầu đánh giá.')
    return data


def aggregate(data,requirements):
    validate_requirements(requirements)
    states={i['id']:i['state'] for i in data['requirements']}
    denominator=sum(i['weight'] for i in requirements if i['applicable'])
    lower=unknown=0
    for i in requirements:
        if not i['applicable']: continue
        weight=i['weight']*100/denominator
        if states[i['id']]=='met': lower+=weight
        elif states[i['id']]=='unknown': unknown+=weight
    return {'lower':round(lower,2),'upper':round(lower+unknown,2),'total':round(lower,2) if not unknown else None,'known_weight':round(100-unknown,2)}
