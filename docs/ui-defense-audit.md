# RecruitAI — UI / defense-readiness audit

> Historical record. Current defense pass, requirements-v2 live outcome and regenerated documents: [defense-verification.md](defense-verification.md). Findings below describe their original run, not the current build.

## Verdict

**Usable as a clearly labeled, supervised prototype demonstration; not ready to claim complete fulfillment of the original proposal.** The public pages and a real candidate-to-recruiter flow render and persist data, but the recruiter queue is not a ranking screen, required-criterion decisions are not represented individually, and the implementation/research method differs from the proposal. These are substantive defense questions, not cosmetic defects. Desktop presentation is usable; the compressed mobile applicant table is not presentation-ready.

This verdict comes from browser observations, screenshots, template/route inspection, and the original Word proposal—not from test counts. No application source was modified.

## Scope and evidence provenance

- Target: `http://127.0.0.1:5000`.
- Proposal: `C:/Users/Admin/Downloads/De_cuong_Tuyen_dung_thong_minh_AI.docx`, fully extracted (166 lines). References below use its section numbers and extraction lines.
- New real Chromium audit: **23 screenshots**, comprising 13 desktop captures at 1440×1000 and 10 mobile captures at 390×844. Full-page screenshots extend beyond these viewport heights.
- Manifest, body text, URLs, button dimensions and console errors: [`evidence/ui-audit/observations.json`](evidence/ui-audit/observations.json). File count/uniqueness and existence were checked programmatically: 23 unique captures, none missing.
- Created two clearly synthetic accounts through HTTP registration/login with CSRF, random password never printed; transferred those sessions into Playwright. Created synthetic job `/jobs/6`, synthetic DOCX and application `/recruitment/applications/6`. These fixtures remain in the local database; no existing record was edited. No real CV used.
- Real browser actions: recruiter job creation; candidate upload → manual professional-field confirmation → application; recruiter changes status and note → candidate reload confirms both persisted. Consent to external AI was deliberately not selected. **No new AI calls in this audit.**
- Inspected public landing, jobs/search-empty; recruiter empty dashboard, create-job form, owner job detail, populated dashboard, empty/populated applicant queue and application detail; candidate dashboard, empty/confirmed CV list, initial CV review, apply panel, application/no-analysis state and saved note.
- Existing evidence `evidence/desktop-application.png` was visually inspected, including its lower analysis section; `evidence/smoke.json` identifies application #5 as a prior live-AI synthetic run. Its score/table observations are **prior captured evidence, not a fresh AI execution or freshly authenticated visit to #5**. This audit does not claim to have independently rerun the provider.
- Console/page errors in new captured run: none. At all ten mobile captures, document scroll width was 390px. This does **not** establish usable mobile tables or accessibility compliance.
- Source reviewed: `templates/{base,home,dashboard,jobs,job_form,job_detail,resume_review,applications,application_detail,analysis,admin}.html` as applicable, recruitment route/model code and existing verification scripts. Admin was source-reviewed only, not browser-tested. No `.env` was read.

## Findings summary

| ID | Severity | Finding | Defense consequence |
|---|---|---|---|
| UI-01 | High | Applicant list is chronological, not ranked, with no analysis/score columns | Cannot demonstrate ranked comparison promised by proposal |
| UI-02 | High | No explicit per-required-requirement three-state assessment | Broad scores do not demonstrate mandatory/optional requirement handling |
| UI-03 | Medium | Baseline, combined score and evidence coverage are too easy to conflate | Examiner may read similarity as fit/probability or mistake coverage for certainty |
| UI-04 | Medium | Mobile applicant table compresses words into narrow columns | No overflow is not equivalent to usable responsive design |
| UI-05 | Medium | Upload success and blank structured profile do not clearly communicate current step | User can mistake text reading for completed extraction |
| UI-06 | Medium | Analysis detail is buried in a narrow left column | Evidence-first explanation is harder to present and inspect |
| UI-07 | Low | Navigation, state wording and note-action wording lack clarity | Adds avoidable explanation during demonstration |
| UI-08 | Low | Demo identity is local to records, not page-wide; repetitive fixtures | Safe labels exist, but public marketing still looks like a live job board |

No critical functional outage was reproduced in the inspected paths. Severity reflects user/defense impact, not security testing.

### UI-01 — Queue is not ranking or comparative screening (High, functional/UX)

**Reproduce:** As recruiter, open `/recruitment/applications` or owner job → “Xem ứng viên”.

**Expected from proposal:** §2 and §4 discuss ranking, comparing applicants per JD, scoring and nDCG@5/Precision@5. A defense should be able to distinguish an operational queue from a ranked recommendation list.

**Actual:** Columns are position/candidate, submission date, status, and profile link. Only a status filter is exposed. `recruitment.py:34–42` orders by `Application.created_at.desc()`; no score ordering. Template has no rank, score interval, coverage, last-analysis status, or per-JD comparison controls. The route accepts a job filter but the queue form does not retain it as a field, so submitting the status filter can drop the job scope.

**Evidence:** [desktop queue](evidence/ui-audit/desktop-queue.png), [mobile queue](evidence/ui-audit/mobile-queue.png); `templates/applications.html`, `recruitment.py:34–42`.

**Recommendation:** Do not describe the current queue as AI ranking. Add a deliberately specified per-job comparison view only if implementation scope is expanded; define how missing scores/intervals and ties behave. At minimum retain job scope and display analysis state. A synthetic one-row list cannot validate ranking quality or top-5 metrics.

### UI-02 — Mandatory vs preferred requirements lack explicit states (High, proposal alignment)

**Reproduce:** Open `/jobs/new`, inspect “Trọng số đánh giá”; compare existing completed analysis #5 evidence.

**Expected:** Proposal §2 and §4 implementation methodology (lines 39, 42, 111–112) require individual mandatory requirements with evidence-supported met / not met / insufficient-information states, separate from preferred criteria.

**Actual:** Job form exposes free-text JD, skill text and three broad weights: skills, experience, education/certification. Result table exposes those three groups with scores, reasons and evidence, plus strengths/gaps/unknowns lists. There is no structured required/preferred designation or requirement-by-requirement three-state matrix. No separate semantic-content component is exposed as proposed. Unknown group scores are supported by template, but this is not equivalent to a requirement matrix.

**Evidence:** [job form mobile](evidence/ui-audit/mobile-job-form.png), prior [completed analysis](evidence/desktop-application.png); `job_form.html`, `analysis.html`, `models.py`.

**Recommendation:** Either implement that explicit representation with evidence and applicable weights or obtain an agreed narrowing of the proposal. Do not imply a narrative “gaps” list demonstrates all original requirements. No claim that the observed score computation is mathematically wrong is made here.

### UI-03 — Metric distinctions need stronger labels (Medium, content/interpretation)

**Reproduce:** Open new application #6 without AI analysis. It shows “Phân tích mức phù hợp”, `Baseline TF-IDF / cosine: 22.61%`, then “Chưa có phân tích AI. Không có điểm được tạo trước khi dịch vụ trả kết quả hợp lệ.” Inspect prior #5 screenshot: baseline 14.34%, combined 100.0 / 100, and 100% weighted data coverage.

**Expected:** Clearly distinguish lexical similarity, AI-assisted weighted assessment, and available-evidence coverage. Proposal explicitly distinguishes similarity from requirement satisfaction and hiring probability.

**Actual:** The caveats exist and are responsible, but the no-score sentence reads inconsistently next to a visible baseline number. Combined result is a bare numeric heading under “Đã phân tích”, without a metric label. “100 / 50%” combines component score and weight in one cell. Coverage is subordinate explanatory prose. Baseline uses the current JD; previous AI runs use saved JD versions, so they may not even refer to identical inputs after edits (the template does show a stale-JD warning).

**Evidence:** [candidate no-AI result](evidence/ui-audit/desktop-candidate-application.png), [recruiter no-consent state](evidence/ui-audit/desktop-recruiter-baseline.png), prior [completed analysis](evidence/desktop-application.png); `recruitment.py:44–54`, `analysis.html`.

**Recommendation:** Label “Độ tương đồng từ vựng (baseline; không phải điểm AI)”, “Điểm đối sánh có trọng số / 100” and “Tỷ trọng tiêu chí đủ dữ liệu”. Say “Chưa có điểm đánh giá AI” rather than no score at all. Separate score/weight columns, state current/saved JD versions next to metrics, and keep probability disclaimer adjacent. Never call 100/100 predictive accuracy.

### UI-04 — Mobile queue is cramped despite passing width assertion (Medium, visual/UX)

**Reproduce:** At 390×844, open recruiter queue with application #6.

**Actual:** Title splits into short fragments, status “Đã nộp” wraps and “Xem hồ sơ” breaks across multiple lines. Date consumes a comparatively wide column. The two navigation bands occupy about 300px before content. The table is squeezed rather than meaningfully adapted. The screen has no document overflow, so the older smoke assertion misses this.

**Evidence:** [mobile queue](evidence/ui-audit/mobile-queue.png), layout measurements in manifest.

**Recommendation:** Use mobile application cards or a purposeful horizontally scrollable table with stable minimum widths. Preserve full candidate/title/action text. Reduce duplicated mobile navigation. Do not certify mobile readiness based only on `scrollWidth <= innerWidth`.

### UI-05 — Initial CV processing state is ambiguous (Medium, workflow)

**Reproduce:** Upload the synthetic DOCX containing Python, Flask, SQL and a REST API project; inspect the review screen before invoking optional AI.

**Actual:** Banner says text has been read and asks to check/confirm professional information, heading says confirm before sharing, but every structured textarea is blank. Source text is visible and optional external AI/manual alternatives are disclosed. Thus no fabricated extraction exists, but the state difference between reading text and extracting fields is weak. On mobile the manual fields and final confirmation are far below source/AI disclosure.

**Evidence:** [desktop initial review](evidence/ui-audit/desktop-review-initial.png), [mobile initial review](evidence/ui-audit/mobile-review-initial.png).

**Recommendation:** Explicit steps: “Đã đọc văn bản → Chọn nhập thủ công hoặc trích xuất AI → Kiểm tra → Xác nhận”. Explain that AI fills fields below, and label unprocessed vs unavailable information. Keep extraction consent separate from later scoring consent. Do not auto-fill invented values just to make the form look complete.

### UI-06 — Evidence is visually secondary and constrained (Medium, visual)

**Reproduce:** Inspect prior completed application screenshot at desktop width.

**Actual:** Very large job heading and a long CV summary precede analysis. The detailed score/evidence table continues in a narrow left column while the right side becomes mostly blank below decision controls. “Điểm / Trọng số” wraps. Repeated evidence and generous vertical spacing lengthen the page. In prior #5, missing certification is correctly noted under clarification even though education/certification gets 100; the grouping makes this explainable only by inspecting JD requirements, not by the score alone.

**Evidence:** [completed application](evidence/desktop-application.png), `analysis.html` and `application_detail.html` structure.

**Recommendation:** Let detailed analysis span the full content width below the top profile/decision summary; add a jump-to-evidence link, named metric summary and clear applicant identity. Show whether certification is required/not applicable rather than treating “no certification information” as automatically a scoring error. Important caveats use 14px muted text in newly measured screens; improve hierarchy if projected, but no WCAG contrast failure is claimed without measurement.

### UI-07 — Navigation and note wording (Low, UX/content)

**Reproduce:** Open authenticated desktop/mobile screens and update application #6 status/note.

**Actual:** Sidebar has no active-page treatment in `base.html`. Global jobs/workspace plus role navigation duplicate mobile space. Recruiter dashboard emits raw `open` rather than Vietnamese status. Note label says it is sent to candidate, but the action button says only update status. Candidate reload did display the saved note and updated status; no email/push delivery was tested or claimed.

**Evidence:** [mobile recruiter dashboard](evidence/ui-audit/mobile-recruiter-dashboard.png), [candidate saved-note readback](evidence/ui-audit/desktop-candidate-note-readback.png); `base.html`, `dashboard.html`.

**Recommendation:** Active navigation with `aria-current`, localized states, and “Lưu trạng thái & ghi chú cho ứng viên”; explain notes are visible in the application page, not an email invitation.

### UI-08 — Demo labeling is truthful but needs a page-wide context (Low, content)

**Reproduce:** Open public jobs list before audit fixture creation.

**Actual:** Five repeated smoke-test positions are all labeled `[MÔ PHỎNG]` in title/company. This is transparent, not fabricated live demand. However the site slogan says “HỒ SƠ THẬT”, public count says positions open, and “Việc làm phù hợp với bạn” is shown even when unauthenticated. There is no page-wide demonstration banner. Repeated smoke rows make the demo look like test residue rather than a considered showcase.

**Evidence:** [desktop jobs](evidence/ui-audit/desktop-jobs.png). Current audit adds another explicitly synthetic job, so this captured five-item count is historical to the capture, not a claim about the current total.

**Recommendation:** Demo banner identifying synthetic records; curate a small, diverse, labeled demonstration dataset before defense without representing it as research data or verified matching. Avoid implying personalized recommendations on a plain public search page.

## Proposal alignment: what can and cannot be claimed

| Proposal expectation | Evidence from this audit | Honest claim |
|---|---|---|
| Post job → receive CV → confirm → apply → status | New browser flow #6, candidate readback | Core manual workflow demonstrated |
| Explained AI score, versions, missing-data handling | Prior live-run screenshot #5; current analysis template has interval and “Chưa rõ” branches | Existing result display and code reviewed; missing-score interval, failure and stale-JD UI not newly browser-exercised |
| Human decision and consent | #6 no-consent message; manual status change; candidate note readback | No AI required for the demonstrated human workflow |
| Compare/rank applicants and evaluate top-5 | Queue is chronological; one new application only | Not demonstrated; list is not ranking |
| Mandatory/preferred requirements, per-requirement evidence | Three broad groups only | Proposal not fully represented in UI |
| React/FastAPI/PostgreSQL; Sentence Transformers as main trial | Repository uses Flask/Jinja; existing local evidence describes SQLite; UI exposes external `combo` | Material architecture/method deviation must be documented and approved, not relabeled as the proposed stack/model |
| Local/non-external option | Manual entry + local baseline works; optional external AI is disclosed | Manual/local baseline path exists; no local semantic-model demonstration in this audit |
| Contact/education/skills/experience/projects/certificates extraction, normalized time handling | Review form has five professional fields, not a contact-profile extraction editor | Do not claim all proposed extraction fields/time logic verified |
| Admin user/skills/activity management | Admin template read only | Not browser-verified here |
| Real labeled dataset and Precision/Recall/F1/nDCG@5/Precision@5 | Only synthetic functional fixtures used; no experiment run | UI screenshots and live provider success are not research validation |

## Empty states and observed behavior that should be retained

- Search with `q=NO_RESULTS_UI_AUDIT` genuinely returns zero jobs and suggests changing terms; empty recruiter queue and dashboard render explanatory text.
- CV confirmation makes missing fields visibly “Chưa có dữ liệu”, rather than inventing values.
- No-AI application explicitly states that no valid AI analysis exists. Recruiter without consent sees a manual-review explanation, not an active analyze button.
- Candidate status/note readback succeeded after recruiter save. Buttons measured in inspected mobile pages were 44px high; primary job/apply/save labels did not become narrow vertical columns. This positive measurement does not extend to table links.
- Simulation labels are present. Keep these even in a polished defense dataset.

## Minimum defense preparation

1. Resolve or explicitly declare UI-01/UI-02 as incomplete, with advisor agreement on scope; document stack and AI-method changes against §3.3.
2. Clarify metric labels and use a script that separately explains lexical baseline, weighted assessment, evidence coverage and uncertainty. Show saved input versions.
3. Prefer desktop for the defense until the queue mobile layout is adapted. Rehearse the complete workflow, including a missing-information example, rather than showing only a perfect-score sample.
4. Present #5 as a prior live provider result on synthetic data, not evidence of extraction/ranking accuracy. #6 in this audit deliberately used manual confirmation and no provider.
5. Curate labeled demo records; show no-consent/manual path and an empty/error path. Do not claim OCR, automatic interviewing, personalized recommendations, automated hiring decisions or email delivery.

## Limitations / untested

No full accessibility audit, keyboard/screen-reader test, performance benchmark, browser matrix, production security review, mobile physical-device test, fresh admin login, multi-candidate ranking experiment, extraction AI invocation, or fresh failed/unknown/stale analysis state was performed. Existing completed-analysis screenshots were reused rather than modifying or impersonating their owner. The local server was reused, not started or stopped. Existing source and credentials were untouched.

All new screenshots are under `docs/evidence/ui-audit/`; the manifest enumerates exact paths by capture name. Report is `docs/ui-defense-audit.md`.
