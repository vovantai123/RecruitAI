"""Evaluate an explicitly supplied labeled dataset, never invent one."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from recruitai.services.baseline import evaluate, research_baseline

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Evaluate labeled CV/JD data (macro metrics).')
    parser.add_argument('dataset',nargs='?'); args=parser.parse_args()
    if not args.dataset:
        print('Chưa có tập gán nhãn; chưa đánh giá thực nghiệm.'); sys.exit(2)
    try:
        data=json.loads(Path(args.dataset).read_text(encoding='utf-8'))
        result=evaluate(data)
        result['baseline']=research_baseline(data['development_corpus'],data['baseline_groups'])
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (OSError,ValueError,KeyError,TypeError) as error:
        print('Không thể đánh giá: '+str(error)); sys.exit(2)
