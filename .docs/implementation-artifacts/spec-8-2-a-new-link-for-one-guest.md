---
title: 'A new link for one guest'
type: 'feature'
created: '2026-11-29'
status: 'review'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '05c050e'
context:
  - .docs/implementation-artifacts/epic-8-context.md
---

## Intent

**Problem:** A personal invitation link may be shared with the wrong person or lost. The couple needs to revoke just that guest's code and issue another one without disrupting their household.

**Approach:** Add a couple-only tier-2 confirmation and an atomic link-rotation service. Keep the old code in a unique deactivation record, update only the selected guest's code, and make the old URL resolve to the same private-invitation page as any unknown code.

**Boundaries & Constraints**

**Always:** Preserve the guest and household answers, consent, allergies, payments and all other guests' codes. Store each retired code durably and never issue it again. Use a signed confirmation tied to guest, household profile/revision and one-time submission ID.

**Never:** Reveal guest data through a retired URL, change another guest's link, rotate on GET, or allow helpers to rotate links.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Valid rotation | Couple confirms for a guest | New unique code belongs to only that guest; old code recorded as inactive; redirect to household with success notice | Clear completion message |
| Old URL | Request uses a retired code | Same private-invitation page and 404 status as an unknown code | No guest/event data, code not echoed |
| Stale confirmation | Household or roster changed after review | No rotation | Ask couple to reopen confirmation |
| Helper / bad scope | Helper, other household, invalid signature or mismatched guest | No rotation | Deny or not found without leaking details |
| Replay | Same successful submission ID is posted again | Idempotent; selected guest's active code stays as rotated | No second rotation |
| CSRF / method | Missing CSRF or non-POST confirmation | No rotation | Standard protection response |

## Code Map

- `wedding/models.py::Guest.code`, `wedding/links.py::new_code` and `resolve_code` -- current unique code and the centralized URL resolver.
- `dashboard/removals.py` and `dashboard/templates/dashboard/household_removal.html` -- signed tier-2/3 confirmation and safe cancellation pattern.
- `dashboard/household.py` and `dashboard/templates/dashboard/household.html` -- couple-only household details and per-guest link actions.
- `wedding/services/households.py::profile_version` and `wedding/models.py::Submission` -- roster binding and one-time writes.
- `tests/test_links.py`, `tests/test_guest_privacy.py`, `tests/test_admin_household_details.py`, `tests/test_household_removals.py` -- resolver privacy, admin access and confirmation patterns.
- `.docs/planning-artifacts/epics.md` Story 8.2, PRD FR-53 and Epic 8 context define the behavior.

## Tasks & Acceptance

**Execution:**
- [x] Persist deactivated codes with a unique constraint and migration/backfill strategy.
- [x] Add an atomic couple-only rotation service with stale checks, code uniqueness, and submission replay protection.
- [x] Add a signed CSRF-protected confirmation and per-person action on the household page.
- [x] Test isolation, revoked URL privacy, never-reuse, stale/replay/helper/CSRF cases; run full tests and style checks.

**Acceptance Criteria:**
- Given a guest on a household page, when the couple confirms the tier-2 dialog, then only that guest gets a new code and the former code is durably deactivated.
- Given the old URL, when requested, then it shows the same generic private-invitation page and status as an unknown code.
- Given the household changes after review, when confirmation is posted, then no link changes and the couple is asked to reopen the dialog.
- Given any other household member, when rotation succeeds, then their code and all household/person records are unchanged.
- Given a replay of the successful confirmation, when posted again, then it does not change the active code again.

## Implementation Notes

- Existing `Guest.code` remains the active code so existing guest routes and link display continue to use one canonical value. A separate deactivated-code table provides durable historical uniqueness without changing how active links resolve. Migration 0023 keeps the guest reference nullable so retired codes remain reserved if a guest is later removed. Replacement generation checks both active and retired codes.

## Verification

**Commands:**
- `uv run pytest tests/test_guest_link_rotation.py tests/test_links.py tests/test_guest_privacy.py` -- pass (121 targeted tests).
- `uv run pytest` -- pass (1,928 tests).
- `uv run ruff check .`, targeted `ruff format --check`, `uv run djlint --check .`, and `uv run python manage.py makemigrations --check --dry-run` -- pass.

**Manual checks:** The local browser redirected the admin URL to sign-in. Authenticated visual and keyboard checks were not performed; HTTP tests cover the confirmation, action, and success message.

## Code review — 2026-11-29

Reviewed implementation at `abebc12`. AC numbers follow the order above.

| Acceptance criterion | Evidence and verdict |
| --- | --- |
| 1. Rotate one link and retire the old one | `wedding/services/link_rotation.py::rotate_guest_link` stores the retired code and replaces only the selected guest's code in one transaction. The main HTTP test asserts both states. |
| 2. Old link is indistinguishable from unknown | Both resolve through the generic invitation fallback. The HTTP test compares 404 status and main HTML and confirms no old token or guest name is shown. |
| 3. Reject stale confirmation | The service compares profile, revision and the expected code. A changed profile is tested with a no-write assertion; a second admin tab rotating the same guest is not explicitly tested. |
| 4. Other records stay unchanged | The rotation test checks the other guests' codes and household/answer snapshots. `new_available_code` also excludes both active and retired codes, with tests for rotation and ordinary new households. |
| 5. Replay is safe | The prior-submission branch and HTTP replay test preserve the issued code and single retirement. Helper and CSRF checks exercise the surrounding permission gates. |

**Browser check.** MT-120 supplement. At 360 × 560 in Edge with an authenticated fictional couple and JavaScript disabled, opened and confirmed rotation using keyboard activation and read the success notice. Old and other member links are covered by the HTTP tests.

- [ ] **P2, confirmation accessibility.** The documented tier-2 dialog for rotating a personal link is a separate confirmation page in both modes. Verify and restore the safe-action focus on opening, focus return on cancellation and focus on the announced result as required by the Epic 8 context. Keep the full-page JavaScript-disabled path verified above.
