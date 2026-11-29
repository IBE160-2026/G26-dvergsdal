---
title: 'The couple registers consent given by phone'
type: 'feature'
created: '2026-11-29'
status: 'review'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'c7d03c9'
context:
  - .docs/implementation-artifacts/epic-8-context.md
---

## Intent

**Problem:** A guest may give consent to store allergy information during a call or another conversation rather than through the website. The couple needs to record that event accurately before recording allergy data.

**Approach:** Add a couple-only, tier-2 confirmation that records a consent-given event for one guest. Capture the channel, current consent-text version, timestamp, and logged-in couple user in the append-only consent history.

**Boundaries & Constraints**

**Always:** Preserve historical consent events. Use the current `CONSENT_TEXT_VERSION`, record the authenticated user and a stable display name, bind confirmation to the reviewed household/guest/consent state, and require a channel. Only the couple may write.

**Never:** Claim that the website showed the consent text when consent was given elsewhere, add allergy values the guest did not provide, overwrite or delete old consent events, or allow helpers to write.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| New consent | Guest has no current GIVEN event; couple selects channel and confirms | Append GIVEN with user, channel, current text version and time; household revision increases | Success notice; allergies may now be added through existing flow |
| Already active | Latest event is GIVEN | No duplicate event | Explain consent is already active |
| Reconsent | Latest event is REFUSED or WITHDRAWN | Append new GIVEN event with the new channel and version | Preserve prior history |
| Stale confirmation | Household/guest/consent state changes after review | No write | Ask couple to review again |
| Helper / bad scope | Helper or guest not in household | No write | Deny or not found without leaking details |
| Replay / CSRF | Same submission reused or POST lacks CSRF | Idempotent replay; CSRF rejection | No duplicate event or unauthorized write |

## Code Map

- `wedding/models.py::Consent` -- append-only consent event; `given_by_user` records couple authorship.
- `wedding/services/consent.py::CONSENT_TEXT_VERSION`, `withdraw_consent` -- current text version, event ordering, household revision and change marker.
- `wedding/services/answers.py::send_answer` -- existing guest-consent event write.
- `dashboard/removals.py` and `dashboard/moves.py` -- signed, CSRF-protected couple confirmation patterns.
- `config/admin_household.py`, `dashboard/templates/dashboard/household.html` -- household details and per-person actions.
- `tests/test_consent_withdrawal.py`, `tests/test_answers_service.py`, `tests/test_admin_household_details.py` -- consent ordering, revision and admin behavior.
- `.docs/planning-artifacts/epics.md` Story 8.3 and PRD FR-31 define the requirement.

## Tasks & Acceptance

**Execution:**
- [x] Add a consent channel field with a migration that labels existing web-submitted events accurately.
- [x] Add an atomic couple-only service with stale-state checks, version/user/channel attribution, revision change and idempotency.
- [x] Add a no-JavaScript channel selection and tier-2 confirmation from the household page.
- [x] Test event attribution/history, allergies remaining consent-gated, permissions, stale/replay/CSRF; run full tests and style checks.

**Acceptance Criteria:**
- Given a guest on the household page, when the couple records consent with a selected channel, then the event stores the actor, channel, current text version and timestamp.
- Given the latest event is active GIVEN, when another registration is attempted, then no duplicate event is written.
- Given a guest whose latest consent was refused or withdrawn, when new consent is recorded, then prior events remain and the latest state becomes GIVEN.
- Given a helper, stale confirmation or replay, when a write is attempted, then unauthorized/stale writes are refused and successful replay is idempotent.
- Given consent is recorded, when the couple later records allergy data through the existing flow, then allergy information is stored under the active consent.

## Implementation Notes

- Existing guest-submitted consent events are channel `website`; withdrawals through the site also use `website`. The new channel is separate from the consent-text version, which remains a deployment-controlled version of the text shown to the guest. Normal code issuance checks both active and retired codes so future households cannot reissue a deactivated one.

## Verification

**Commands:**
- `uv run pytest tests/test_consent_registration.py tests/test_consent_withdrawal.py tests/test_answers_service.py tests/test_guest_link_rotation.py tests/test_links.py tests/test_households.py tests/test_admin_household_details.py tests/test_admin_rsvp.py` -- pass (169 focused tests).
- `uv run pytest` -- pass (1,937 tests).
- `uv run ruff check .`, `uv run djlint --check .`, `uv run python manage.py makemigrations --check --dry-run` -- pass (105 focused tests).

**Manual checks:** Authenticated browser review was unavailable because the local admin redirects to sign-in. Automated HTTP tests cover channel selection, confirmation, success feedback, CSRF, and helper denial; keyboard and JavaScript-disabled checks remain for review.

## Code review — 2026-11-29

Reviewed implementation at `abebc12`. AC numbers follow the order above.

| Acceptance criterion | Evidence and verdict |
| --- | --- |
| 1. Capture actor, channel, version and time | `register_consent` appends one GIVEN event, and `test_couple_records_channel_actor_text_version_and_time` asserts all fields after the signed HTTP flow. |
| 2. No duplicate active event | The service refuses when latest is GIVEN; `test_active_consent_cannot_be_registered_twice` asserts unchanged count and feedback. |
| 3. Refusal/withdrawal history survives | The service appends without deleting previous events. The withdrawal-to-GIVEN path asserts the full prior history; a latest REFUSED-to-GIVEN case has no dedicated assertion. |
| 4. Role, stale state and replay | The view and service gate writes; tests assert helper's GET denial, CSRF, stale profile with unchanged event count, and confirmed POST replay. Add explicit helper POST and latest-consent-change cases if expanding this coverage. |
| 5. Recording allergy data afterwards | The registration test checks active consent and the appearance of the allergy input. `wedding/services/answers.py::_apply_couple_allergies` is the persistence path, but the two-step registration-and-save contract is unproven by the registration test. |

- [ ] **P1, consent verification.** Extend the request test through the existing couple RSVP flow and assert the new allergy is stored, then cover the refused-to-GIVEN case and no write after an intervening consent change.
**Browser check.** MT-121 supplement. At 360 × 560 in Edge with an authenticated fictional couple and JavaScript disabled, selected Telefon, opened and confirmed consent using keyboard activation, and read the channel-specific result.

- [ ] **P2, confirmation accessibility.** The documented tier-2 dialog for recording consent is a separate confirmation page in both modes. Verify and restore the safe-action focus on opening, focus return on cancellation and focus on the announced result as required by the Epic 8 context. Keep the full-page JavaScript-disabled path verified above.
