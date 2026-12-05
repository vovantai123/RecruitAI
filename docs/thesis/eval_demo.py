"""So sánh điểm AI (theo yêu cầu) với baseline TF-IDF trên dữ liệu demo. Ghi kết quả ra eval_demo.json."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from recruitai import create_app
from recruitai.models import Application, Analysis
from recruitai.services.ai import redact, redact_profile
from recruitai.services.baseline import similarity
from recruitai.services.ranking import comparison

app = create_app()
rows = []
with app.app_context():
    for x in Application.query.filter(Application.job_id.in_([9, 10])).order_by(Application.job_id, Application.id):
        text = redact_profile(x.resume_snapshot['profile'], [x.candidate.name, x.candidate.email])
        jd = redact(x.job.description + '\nKỹ năng: ' + (x.job.skills or ''))
        analyses = Analysis.query.filter_by(application_id=x.id).order_by(Analysis.id.desc()).all()
        c = comparison(x, analyses)
        latest = next((a for a in analyses if a.status == 'complete' and a.result), None)
        states = [r['state'] for r in latest.result['assessment'].get('requirements', [])] if latest else []
        rows.append({'job': x.job.title, 'job_id': x.job_id, 'application': x.id, 'candidate': x.candidate.name,
                     'tfidf': round(similarity(text, jd) * 100, 2), 'lower': c.get('lower'), 'upper': c.get('upper'),
                     'total': c.get('total'), 'state': c.get('state'), 'states': states,
                     'attempts': [a.status for a in analyses]})
out = Path(__file__).parent / 'eval_demo.json'
out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
print('saved', out, len(rows))
