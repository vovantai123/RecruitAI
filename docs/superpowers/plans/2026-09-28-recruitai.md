# RecruitAI Implementation Plan

**Goal:** Implement and verify the approved Vietnamese Flask recruitment website in E:/RecruitAI.
**Architecture:** Flask application factory, feature blueprints, Jinja2, SQLAlchemy, private file storage, server-side AI adapter.
**Tech Stack:** Python 3.11, Flask, Flask-Login, Flask-WTF, Flask-Migrate, requests, pypdf, python-docx, pytest, Waitress.
**Spec:** ../specs/2026-09-28-recruitai-design.md

## Global Constraints
Work only in E:/RecruitAI. API base https://openai.clawcode.one/v1; exact model combo. Never commit secrets, uploads or databases. No fabricated AI results. No public deployment. User explicitly approved continuing implementation in this directory; execute continuously without another design-approval request.

## Review Focus
- Cross-user CV access must return 403/404.
- Provider failures and malformed JSON must show actionable errors, not scores.
- Changed JD must not silently overwrite old analysis provenance.
- Missing criteria must produce uncertainty rather than automatic rejection.
- Hostile documents, huge ZIP expansions and embedded prompt instructions must not bypass limits or control execution.

## Execution ledger
Record RED/GREEN commands and decisions in docs/implementation-progress.md. Create feature branch, not a separate directory, because the user explicitly chose this project directory. Every task uses vertical TDD and runs the full existing suite before completion.

## Task 1: Accounts and functioning job board
Files: recruitai/__init__.py, extensions.py, models.py, auth.py, jobs.py; templates/base.html, auth/*.html, jobs/*.html; tests/test_accounts_jobs.py; requirements.txt; .gitignore; .env.example.
Interfaces: create_app(config=None) returns Flask; shared db; User with role candidate/recruiter/admin; Job owned by recruiter.
- [ ] Write first test: app=create_app(test_config); GET / returns 200 and Vietnamese job-board heading. Run pytest, confirm missing feature failure, implement factory and real template, rerun.
- [ ] Add one test at a time for registration, login/logout, password hashing, invalid role, CSRF, inactive users and recruiter-only posting; run RED, implement, run GREEN.
- [ ] Add posting/edit/close/search/detail workflow tests including foreign-owner denial and validation; implement routes and responsive UI.
- [ ] Run full pytest suite and commit tracked source without credentials.

## Task 2: Private CV and applications
Files: candidates.py, recruitment.py, services/documents.py, templates/candidates/*.html, templates/recruitment/*.html, tests/test_documents.py, tests/test_applications.py.
Interfaces: read_document(path) returns text or controlled document error; Resume belongs to candidate; Application uniquely relates candidate/job and stores resume snapshot.
- [ ] Write DOCX parsing test with in-memory python-docx document; run RED, implement real parsing, GREEN.
- [ ] Add PDF text, image-only, locked/corrupt documents, extension mismatch, 10MB limit and ZIP expansion limit tests sequentially; implement validated private storage.
- [ ] Add upload, review/edit structured information, download ownership and deletion behavior tests sequentially.
- [ ] Add end-to-end application test and negative tests for duplicate submission, closed job and foreign recruiter access; implement snapshots, recruiter list and status changes.
- [ ] Run full suite and commit.

## Task 3: Real AI analysis with transparent scoring
Files: services/ai.py, services/scoring.py, templates/recruitment/analysis.html, tests/test_ai.py, tests/test_scoring.py.
Interfaces: AI client returns validated extraction/assessment objects; controlled errors never expose tokens. Scoring produces component evidence and total or uncertainty interval. Analysis persists inputs, provider, model and prompt version.
- [ ] Add extraction schema test; fail, implement API adapter with server-side environment config, finite timeout and validated JSON, pass.
- [ ] Add one test each for missing key, HTTP failures, malformed schema, out-of-range score and prompt-injection-style CV input; mock network only in unit tests.
- [ ] Add consent gate, contact redaction, unsupported-evidence rejection and source excerpts tests; implement before enabling provider requests from UI.
- [ ] Test known weighted score, unknown criteria interval and invalid weights; compute all aggregation on backend rather than accepting AI total.
- [ ] Add analysis snapshots/history and stale-JD tests; implement real analysis UI with visible errors/retry and human-only hiring decisions.
- [ ] Run synthetic live API check only when private runtime credential has been supplied. Never report mocked success as provider success.
- [ ] Run full suite and commit.

## Task 4: Administration and research evaluation
Files: admin.py, cli.py, services/baseline.py, scripts/evaluate.py, tests/test_admin.py, tests/test_evaluation.py.
- [ ] Test CLI admin creation and no public admin role; implement CLI and admin views.
- [ ] Test account/job state controls, skills maintenance and audit visibility, including CSRF/ownership failures.
- [ ] Test TF-IDF baseline and ranking metrics against small explicitly synthetic fixtures; implement baseline and evaluation CLI requiring labeled input.
- [ ] Test missing dataset produces no claimed research metrics.
- [ ] Create migrations, run upgrade on clean temporary database, verify suite, commit.

## Task 5: Real workflow verification and handoff
Files: README.md, run.py, start.bat, scripts/smoke.py, docs/verification.md.
- [ ] Install into E:/RecruitAI/.venv, pin resolved dependencies, run full pytest.
- [ ] Start Waitress bound to 127.0.0.1 only, health-check separately.
- [ ] Use browser desktop/mobile to verify public page, account forms and actual stored workflow. Fix console/server errors; capture evidence.
- [ ] Run synthetic full path with live combo API after credentials are available; record status/model/result summaries without key or raw sensitive payload.
- [ ] Independent reviewer checks full branch against spec; fix important findings with regression tests.
- [ ] Provide actual URL, startup instructions, truthful test output, and any remaining blockers. Do not claim completed research experiments without labeled real data.
