# Final local verification

> Historical record. Current defense pass, requirements-v2 live outcome and regenerated documents: [defense-verification.md](defense-verification.md). Findings below describe their original run, not the current build.

After fixes in f39c05df21a34a4f50953b82765422a6313a078b, parent reran:
- `.venv/Scripts/python -m pytest -q`: 30 passed in 24.12s.
- `git diff --check`: passed.
- Restarted Waitress to load corrected code; GET / returned HTTP 200.
- `.venv/Scripts/python scripts/smoke.py --live-ai`: passed real Chromium registration, recruiter job posting, synthetic DOCX upload, confirmation, application, live combo assessment persisted, recruiter interview status persisted/read back, desktop/mobile layout assertions. Browser console errors: [].
- Evidence: docs/evidence/smoke.json, latest synthetic job /jobs/5 and application /recruitment/applications/5. Run UTC stamp 20260928103748.

API credential is private runtime configuration in gitignored .env; never included in source or evidence.

Resolved review findings: concurrent JD/weight snapshot mismatch; incorrect removal of professional year ranges; contact labels bypassed by field prefixes. Regression tests cover each.

Limitations: localhost-only deployment, synchronous AI calls, no OCR/email/password-reset/rate-limiting or background queue. No labeled real-world dataset has been evaluated; no research accuracy claims. Existing applications retain immutable resume snapshots and associated CV deletion is restricted. Responsive navigation polish is deferred. Use synthetic data until deployment security and data retention policy are reviewed.
