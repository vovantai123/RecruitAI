"""One real-provider diagnostic on an explicitly synthetic saved snapshot."""
import ast,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from recruitai import create_app
from recruitai.models import Analysis
from recruitai.services import ai
from recruitai.services.requirements import assess_requirements
app=create_app()
with app.app_context():
 a=Analysis.query.filter_by(id=3).one()
 assert a.application_id==7 and a.prompt_version=='requirements-v2'
 tree=ast.parse((ROOT/'recruitai/services/ai.py').read_text(encoding='utf-8'))
 fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='assess_individual')
 system=next(ast.literal_eval(n.value) for n in fn.body if isinstance(n,ast.Assign))
 payload={'cv':a.cv_snapshot['text'],'jd':a.jd_snapshot['description'],'requirements':a.jd_snapshot['requirements']}
 result=ai.completion(system,payload,app.config['OPENAI_API_KEY'])
 try:assess_requirements(result,payload['cv'],payload['requirements']);validation='passed'
 except ai.AIError as e:validation=str(e)
 report={'synthetic':True,'real_provider':True,'payload':payload,'response':result,'validation':validation}
 (ROOT/'docs/evidence/defense/provider-probe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(report,ensure_ascii=False,indent=2))
