# Proposal alignment changes — implemented scope

Original source: `C:/Users/Admin/Downloads/De_cuong_Tuyen_dung_thong_minh_AI.docx`, especially §§3.3–3.4 and §4 implementation/evaluation protocol. Historical UI audit remains evidence of the pre-change build, not a current verdict.

## Product changes
- Recruiter queue search (`q`): case-insensitive match over candidate name, email and confirmed profile fields, combined with the existing job/status filters. Search only narrows the ranked queue; group-by-JD ordering and all ranking semantics are unchanged.
- Recruiter queue groups by JD and orders known applicable scores descending; ties use application ID ascending. Uses latest completed analysis matching current JD version and submitted CV version. A later failed attempt does not erase a valid completed result. A later applicable unknown result supersedes older known scores. Unknown, stale and absent analyses are unranked (not zero). Job filter survives status filtering. Cards replace the compressed applicant table.
- Optional `Job.requirements` JSON contract: unique IDs, exact requirement text, mandatory/preferred, finite nonnegative weight and explicit applicable boolean. Up to 50 requirements; at least one applicable positive weight. Empty list preserves legacy three-group scoring. Current editor is progressively enhanced requirement rows with validated JSON fallback (see defense-verification.md).
- New combo requirement assessment contract: exactly one result per ID, met/not_met/unknown, exact CV quote(s), exact requirement/JD quote, reason. Missing evidence cannot produce met/not_met. Quotes validate source membership, **not semantic entailment or factual truth**. The human must check whether a quote actually supports the conclusion. No automatic rejection.
- Backend converts met=1, not_met=0, unknown=[0,1], excludes inapplicable requirements and normalizes remaining weights. Snapshots keep requirement configuration and `requirements-v2` prompt version; old analyses remain renderable. This is a changed scoring method, not an embedding component or measured improvement.
- Original CV download is recruiter-only on `/recruitment/applications/<id>/download`; owned job and matching resume/candidate ownership required. Anonymous, candidates and unrelated recruiters cannot use this route. Candidate original download remains unchanged. Successful recruiter downloads are audited.
- Extraction review distinguishes read text, optional AI extraction, manual entry and user confirmation. Analysis spans the content width below profile/decision columns. AI, lexical similarity and evidence coverage are labeled separately. Active navigation and visible note-delivery wording added. No fake metrics.

## Evaluation protocol
`ranking_metrics`: integer labels 0–3 only, relevance >=2 positive, minimum five per group, k=5 only. nDCG gain=2^label-1, log2 discount; Precision denominator=5. Short groups raise instead of silently producing misleading metrics.
`research_baseline(development_corpus, groups)` fits one TF-IDF vectorizer on supplied development documents, transforms held-out groups without refitting, scores cosine, ties by candidate ID. CLI requires `development_corpus` and `baseline_groups` in addition to existing extraction/ranking inputs. A baseline group has `jd` and >=5 `candidates`, each with unique string `id`, `text`, integer `label`. The caller still must guarantee split provenance, person/JD disjointness, deduplication and comparable proposed-model rankings. UI lexical baseline remains pair-fit and is **not** the research baseline.

## Migration and evidence
Revision `20260928_requirements` adds a nonnullable JSON column defaulting to []. SQLite backup made under Hermes scratch before upgrade. Existing user/resume/application/analysis/skill/audit rows and every previous job column compared exactly equal after migration; six jobs received []. `flask db check`: no drift. Parent server on port 5000 was not restarted.
Unit/integration tests use synthetic fixtures and a mocked provider boundary for the new contract; this is not production AI output or a live API verification. No new labeled dataset, research results or provider claims.

## Explicit unresolved obligations
- Skill catalog currently stores names only; no extraction/scoring normalization or synonym contract. Remains missing.
- No structured employment interval union or reliable date parser; a prompt caution is not an implementation. Remains missing.
- No separate semantic embedding pipeline or ablation, no contact extraction editor, no research dataset/splits/annotator agreement, per-field research report or latency/fairness evaluation.
- Fresh desktop/mobile and live requirements-v2 verification now recorded in docs/defense-verification.md on port5001. Earlier screenshots remain historical.
- Row editor implemented and browser-submitted in the defense pass; raw JSON remains a no-JavaScript/invalid-input fallback.

## Document regeneration handoff
Generator/current_content.py, DOCX/PDF and 22-entry traceability regenerated in the defense pass. All prose was replaced with current implementation status, preserving unresolved commitments, original cover and seven headings; see document-verification.json and review page renders. UI pair-fit and research development-fit baselines remain explicitly separate.
