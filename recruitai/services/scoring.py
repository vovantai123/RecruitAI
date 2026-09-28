import math
from .ai import AIError


def validate_weights(weights):
    if set(weights)!={'skills','experience','education'} or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=100 for v in weights.values()) or sum(weights.values())!=100:
        raise ValueError('Trọng số phải không âm và tổng bằng 100.')


def validate_assessment(data,source,weights):
    validate_weights(weights)
    if not isinstance(data,dict) or set(data)!={'criteria','strengths','gaps','unknowns'} or not isinstance(data['criteria'],dict) or set(data['criteria'])!=set(weights): raise AIError('Cấu trúc đánh giá AI không hợp lệ.')
    for key,item in data['criteria'].items():
        if not isinstance(item,dict) or set(item)!={'score','evidence','reason'}: raise AIError('Tiêu chí AI không hợp lệ.')
        value=item['score']; evidence=item['evidence']
        if value is not None and (type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=100): raise AIError('Điểm AI ngoài khoảng 0–100.')
        if not isinstance(item['reason'],str) or not item['reason'].strip() or len(item['reason'])>3000: raise AIError('Thiếu giải thích tiêu chí.')
        if not isinstance(evidence,list) or len(evidence)>30 or any(not isinstance(e,str) or not e.strip() or e not in source for e in evidence): raise AIError('Bằng chứng AI không có trong hồ sơ.')
        if value is not None and not evidence: raise AIError('Điểm không có bằng chứng. Cần trả null khi chưa đủ dữ liệu.')
    for key in ('strengths','gaps','unknowns'):
        if not isinstance(data[key],list) or len(data[key])>30 or any(not isinstance(v,str) or len(v)>3000 for v in data[key]): raise AIError('Nhận định AI không hợp lệ.')
    return data


def score(data,weights):
    validate_weights(weights)
    lower=0; uncertain=0
    for key,weight in weights.items():
        value=data['criteria'][key]['score']
        if value is None: uncertain+=weight
        else: lower+=value*weight/100
    lower=round(lower,2); upper=round(lower+uncertain,2)
    return {'lower':lower,'upper':upper,'total':lower if not uncertain else None,'known_weight':100-uncertain}
