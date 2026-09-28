# Defense readiness — verified current pass

## Outcome
- Progressive requirement rows replace routine JSON editing: text, mandatory/preferred, finite weight, applicability, add/remove; stable IDs, max 50, positive applicable weight guard, plain DOM text (no HTML injection), invalid JSON and no-JS fallback retained. Backend contract unchanged.
- TDD: browser test failed because add button absent → passed; prompt-source regression failed → passed; screenshot-driven checkbox alignment regression failed (`block` vs `flex`) → passed. Final full suite: **41 passed in 54.05s**. Earlier same suite before CSS refinement: 41 passed in 52.37s (quoted in generated documents, an actual run).
- `compileall -q recruitai scripts tests docs/deliverables` exit 0; `flask --app run:app db check`: **No new upgrade operations detected.** `git diff --check` exit 0, only LF/CRLF warnings.

## Real provider, not production mocks
`scripts/defense_verify.py` uses actual HTTP auth/CSRF, Chromium submission, real SQLite persistence and actual combo API. Accounts/CV/JD explicitly synthetic; passwords generated in memory and never logged. App loads private configuration normally; no .env content read/printed.

First run: job/application #7, analysis #3, requirements-v2 **failed**, error `Bằng chứng JD không hợp lệ.`, result null. `initial-failure.json` preserves that report (its screenshot filenames were superseded by the later run; do not treat those PNGs as failure captures). A real diagnostic repeat in `provider-probe.json` showed quotes `Python required.` / `AWS certification preferred.` / `SQL optional.` from general JD, whereas each requirement text was only `Python` / `AWS certification` / `SQL`. Fixed prompt to explicitly copy requirement text, with counterexample; did not relax validator, manufacture quotes, or inject outputs.

Second run UTC **20260928111952**:
- http://127.0.0.1:5001/jobs/8
- http://127.0.0.1:5001/recruitment/applications/8
- Analysis #4, prompt `requirements-v2`, model alias `combo`, status `complete`.
- Exact persisted score: `{"lower":70.0,"upper":100.0,"total":null,"known_weight":70.0}`.
- r1 Python: met, CV quotes `skills: Python SQL` and `Built REST APIs using Python.`, JD quote `Python`, weight70 applicable.
- r2 AWS certification: unknown, CV evidence [], JD quote `AWS certification`, weight30 applicable.
- r3 SQL: met, CV quote `skills: Python SQL`, JD quote `SQL`, weight20 **not applicable**.
- Re-ran source membership validator against saved snapshots and independently recomputed backend aggregation: exact match.
- Queue initially **Chưa đủ dữ liệu**, range70–100, no fabricated point score. After actual browser JD edit/readback: **Lỗi thời / cần đánh giá lại**. This fixture is deliberately stale now; rerun analysis for a current result.
- Original CV download owner HTTP200, bytes equal uploaded DOCX; candidate and unrelated recruiter HTTP403, anonymous HTTP302. Download SHA256 in JSON; no real CV.
- Full exact response/reasons and queue text: `docs/evidence/defense/verification.json`.

## Browser and visual evidence
- Actual Chromium: desktop1440×1000 and mobile390×844; form submission and edit readback preserve all three requirement objects. All seven E2E screenshots verified to exist; no document horizontal overflow; pageerror list empty.
- Screenshots in `docs/evidence/defense/`: desktop/mobile editor, result, queue and desktop stale. Source quote cards, mobile queue and row controls visually inspected. No fake research stats. Mobile queue cards usable; long names still wrap, explanatory density remains.
- Extra `mobile-editor-refined.png` is a separate Flask-test-client-rendered HTML + actual current CSS/JS Chromium capture, **not another provider E2E**. It verifies refined 16px inputs and aligned clickable applicability label, after a regression test. Final crop visually confirms alignment.
- Ranking order/tie/latest failed/unknown/old version semantics covered by existing `tests/test_alignment.py`, not a live multi-candidate ranking-quality experiment. Latest live run only one candidate.
- Surface Configure; kept Segoe UI/palette, no hero/gradient/decorative stats. No full WCAG, physical mobile device or browser matrix certification.

## Word/PDF artifacts
Current generator `docs/deliverables/build_documents.py` plus `current_content.py` rewrites all stale narrative, not just trace IDs. Keeps all 22 original commitments and unresolved research obligations. Distinguishes legacy three-group scores from requirement-state backend aggregation, and UI pair-fit baseline from development-fit research baseline.
- `De_cuong_RecruitAI_dong_bo.docx` and `.pdf`: **8 pages**, original cover text/art preserved, **seven original top-level headings**.
- `Huong_dan_trinh_bay_RecruitAI.docx` and `.pdf`: **11 pages**, architecture/formulas, route guide, T01–T22 matrix, live outcome/failure, demo, defense Q&A/checklist.
- `traceability.json`:22 entries; `document-verification.json`: actual hashes, page counts and bounds.
- Both DOCX package validators: `{"ok":true,"issues":[]}`. LibreOffice rendered actual files; PyMuPDF verified every page has text and no text blocks outside page. All19 page renders inspected in five contact sheets after final formatting fixes (consistent footer, source paragraphs kept together, shorter reference URL). No clipping or obvious missing Vietnamese glyphs. Some intentionally sparse section pages; blank personal details retained for student to fill. This is not Microsoft Word UI certification or XML-schema certification.
- Original cover image byte-identical and first29 paragraphs equal source. Text readbacks under `review/`; stale excess page PNGs removed. Source includes no invented accuracy, no claimed known model behind combo.
- LibreOffice emitted a platform-independent-library warning but converted both successfully; document tools emitted fitz deprecation warning. Neither is a render failure. Pillow was installed locally for contact sheets; not an app runtime dependency.

## Server handoff and remaining work
Updated Waitress on **http://127.0.0.1:5001**, process **proc_9a40a0cb9caf**, launcher PID18216, application PID24916. Parent port5000 process was not killed or restarted; parent should restart5000 later if desired. Process handoff requested before finishing.

Still missing: skill alias normalization, structured employment interval union, contact extraction editor, separate embedding pipeline/ablation, real labeled dataset/splits/agreement/per-field report, latency/fairness evaluation, production hardening and full privacy deletion/withdrawal. Live extraction not repeated in this pass. Quote provenance is not semantic correctness; successful synthetic API run is not research accuracy or reliability proof. Original commitments remain explicit rather than removed.
