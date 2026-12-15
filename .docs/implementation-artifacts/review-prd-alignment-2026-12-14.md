# PRD-to-build alignment review · 2026-12-15

## Scope and method

Compared the PRD's course-version scope and functional requirements (FR-1–FR-78) and non-functional requirements (NFR-1–NFR-9) with the epic/story map, implementation specs and code references, test plan, README, architecture decision AD-5 and deployed course demo. The latest code PR #166 checks passed on SQLite and PostgreSQL, including lint. On the audit edits, Ruff, Ruff format, djLint and `git diff --check` passed; no test suite was rerun because these changes only update requirements, historical notes and code comments.

## Findings corrected

1. **Database decision, D15:** the PRD said SQLite was used locally and in production. The architecture and deployed setup use SQLite locally and PostgreSQL through Neon in production, selected by `DATABASE_URL`. D15 now records the later 2026-11-30 hosting decision.
2. **Envelope preview, section 3.3:** the PRD said the envelope link preview had not been built. Part C shipped on 2026-12-13 and Rikke confirmed it in SMS and Messenger on 2026-12-14; the PRD now says so.
3. **Wedding location, overview and FR-10:** the PRD overview implied the ceremony was at Hardingasete. It now distinguishes the ceremony at Strandebarm kirke from the celebration/weekend stay at Hardingasete. FR-10 names the church, address label, 15-minute drive and the decision to omit kilometres from guest copy.
4. **Practical information source:** the approved content draft still had “11 km” in guest-facing ceremony copy and did not label the church address. It now follows Rikke's final wording. The guest-facing page, Story 7.4 notes and MT-158 agree; the distance in kilometres remains only as an internal planning fact in the story/PRD history.
5. **Tier list and round-five requirements:** the PRD's T1 guest-flow list still included removed FR-17. It now explicitly stops at FR-16 and notes FR-17/FR-18 were removed. In `epics.md`, the Story 2.2 user story, current ACs and FR traceability still described the old two-choice day form, an RSVP hike step, hike edits after the deadline, and a hike-interest count. The active programme guidance in `EXPERIENCE.md` also said guests chose the hike in the RSVP form. These now match FR-9, FR-14, FR-17 (removed), FR-42 and FR-54: three day choices including Thursday, hike information only in the early-arrival sheet, and a Thursday count in the admin summary. Consent-step wording now matches FR-26's short text and privacy pop-up. The generated Epic 2 context was aligned with that flow. Original Stories 2.2, 2.5 and 2.6a specs now say they are historical snapshots superseded by round five 2b, so their first-version hike/day requirements are not mistaken for the current contract. Current code comments no longer cite FR-17 as active.
6. **Product brief:** the summary and course-scope text still implied a Hardingasete ceremony, arrival/hike RSVP fields, a site question form, full helper access and consent details inline. These now match the PRD; the original proposal decisions remain in its dated history, and the brief points readers to the PRD for current acceptance criteria.

## Functional requirement trace

The PRD's in-scope functional requirements are represented by completed stories in the implementation status and have corresponding automated or documented manual checks:

| PRD requirements | Story trace |
|---|---|
| FR-1–FR-6, access and privacy of personal links | 1.2, 1.4b–1.4c, 1.8 |
| FR-7–FR-11, invitation and information pages | 1.5–1.8, 7.4 |
| FR-12–FR-24, RSVP, check page, receipt and status | 2.1–2.9; 7.3 for form pop-ups and exit warning |
| FR-25–FR-31, consent and allergy handling | 2.4, 2.6b, 7.2, 8.3 |
| FR-32–FR-36, FR-71, guest prices and payments | 2.3, 2.7, 5.1–5.5 |
| FR-37–FR-39, FR-41–FR-42, FR-63–FR-64, changes and deadline (FR-40 is [2027]) | 4.1–4.5 |
| FR-46–FR-51, FR-53, guest/admin access and links (FR-52 is [2027]) | 3.1, 6.1, 6.3–6.5, 8.1–8.2; 8.5 for the PC overview |
| FR-54–FR-58, summary, attention list and allergy list | 3.2–3.4, 6.2 |
| FR-59–FR-61, payment administration | 5.2–5.4 |
| FR-65–FR-66, price warning and privacy page | 8.4, 7.1 |
| FR-68–FR-75, test data, expected results and count rules | 1.3, 2.2–2.6, 3.5 |
| FR-78, keeping an interrupted answer | 2.9 |

FR-43–FR-45 were explicitly removed in the PRD. FR-40, FR-52, FR-62, FR-67, FR-76 and FR-77 are marked [2027] in the PRD and belong to the later real-wedding readiness scope, not the course-version delivery. Section 3.3 also marks optional features; the envelope is now implemented, while features such as a gift list, English translation and print page remain optional.

## Non-functional requirements and remaining scope

| NFR | Current evidence and scope |
|---|---|
| NFR-1 Reliability | Save/error handling and private links are covered by stories and tests; Rikke confirmed the envelope preview in SMS and Messenger (MT-157; Messenger may still show only the address on iPhone). The PRD's final channel/device check (including email and Android/iPhone), uptime window, backups, monitoring and pilot are 2027 launch work. |
| NFR-2 Correct numbers | Stories 1.3, 2.2–2.6 and 3.5 use the hand-worked `expected.toml` fixture; CI checks SQLite and PostgreSQL. The full review recorded 2,437 passing tests, 4 skipped. |
| NFR-3 Privacy | Consent, access controls, privacy copy and fictional test data are implemented and covered in the stories/tests. The real hosting agreement and deletion of real data are 2027 operational work. |
| NFR-4 Security | Link privacy, authentication, CSRF, helper authorization and rate limiting (including slowdowns for guessed links) are implemented with tests. Production secure-cookie settings exist in code, but live cookie and synthetic-RSVP verification remains a before-launch manual check (DW-24). App logs redact codes and searches; Rikke accepted the Vercel Hobby request-log path visibility for one hour (DW-05). |
| NFR-5 Accessibility | Automated axe checks and documented keyboard, responsive and reduced-motion checks are strong evidence, but not a WCAG 2.2 AA certification. Rikke reported MT-137 (front-page scroll hint with a screen reader and forced colors), MT-138 (Chrome on iPhone 13, iOS before 27.3, and the no-scroll-animation fallback) and MT-161 (RSVP error summary with a screen reader) approved on 2026-12-15. The manual test plan records her confirmation; the exact iOS version, fallback browser/version, readers for MT-137/161 and detailed observations were not supplied. |
| NFR-6 Ease of use | Phone-first layouts, plain Norwegian, saved drafts and manual user/browser checks are documented. Rikke confirmed on 2026-12-14 that the older guest test was good (MT-158). The exact elapsed time was not included in that confirmation, so this report does not assert a measured result against the under-10-minute threshold. |
| NFR-7 Performance and size | The 2026-12-12 demo measurement records a 2.6 s LCP on slow 4G after reducing the front page from 811 KB to 702 KB. Rikke confirmed on 2026-12-14 that the page feels faster on her phone. Cold starts around 2 s remain an accepted host limitation. |
| NFR-8 Runnability | Fresh local install and startup followed the README during the 2026-12-13 site review; test/runtime commands and fictional test data are documented. |
| NFR-9 Maintainability | CI runs tests, Ruff and djLint; `.env.example` documents environment differences, and stories trace to PRD IDs. |

- Rikke confirmed MT-137/138/161 as approved on 2026-12-15; the test plan records their results and `issues.md` marks the checks complete. MT-158, the older guest test and the subjective phone speed check were confirmed by Rikke on 2026-12-14; MT-160 (Eva's singular “du” wording) was confirmed on 2026-12-15. The exact SM-3 elapsed time was not supplied. These are QA follow-ups, not missing PRD-to-code mappings.
- The confirmed Volve title is «Business Development Manager». Story 7.4, the mockup, content source and placeholder test have been updated; no title placeholder remains in the guest pages.
- `.docs/implementation-artifacts/sprint-status.yaml` is refreshed to 2026-12-15 and its retrospective action statuses have been reconciled with the evidence in the stories, `deferred-work.md`, test plan and session logs.

## Result

No remaining mismatch was found in the PRD-to-story-to-implementation trace checked for the course version after the corrections above and the 2026-12-14 content update. This document/code-reference cross-check is not a fresh retest of every feature, and it does not mean all NFR target measurements or 2027 launch operations are complete; the remaining checks are listed above. Future production requirements and optional features remain explicitly marked and documented. Rikke has confirmed MT-158, the older guest usability test, the subjective phone speed check and MT-160; the exact SM-3 duration was not stated. The remaining manual checks do not change the code-to-PRD trace.

**Sources:** [PRD](../planning-artifacts/prds/prd-aill-handle-it-2026-11-07/prd.md), [epics](../planning-artifacts/epics.md), [Story 7.4](spec-7-4-programme-and-practical-information.md), [manual test plan](../../docs/manual-test-plan.md), [deferred work](deferred-work.md), [README](../../README.md).
