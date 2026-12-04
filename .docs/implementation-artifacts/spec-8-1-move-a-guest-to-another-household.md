---
title: 'Move a guest to another household'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '9b9d073099c28c4d2e51a0496952c8195f0cba5a'
context:
  - .docs/implementation-artifacts/epic-8-context.md
---

## Intent

**Problem:** The guest list can create, edit and remove households, but it cannot move a person while retaining their invitation link and personal records. The couple needs to correct household membership without losing consent or allergy history.

**Approach:** Add a couple-only, tier-2 confirmed move action. In one transaction, remove the guest's attendance answer, preserve the guest record and personal data, update both household revisions, and reject moves that would empty a household or create duplicate payment messages.

**Boundaries & Constraints**

**Always:** Keep the guest's code, consent and allergy records. Retain both household-level answer and payment records; only the moved person's `PersonAnswer` is cleared. Enforce couple-only access in the service, use a signed confirmation bound to source, target, guest, revision/profile and one-time submission id, and preserve no-JavaScript operation.

**Never:** Create a duplicate guest or link, move a household-level payment/report, or allow the last member to leave their household.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Valid move | Guest belongs to source; distinct target has room; both messages are unique | Guest moves, retains link/consent/allergies; their attendance answer is cleared; both revisions rise once | Redirect to destination household with success notice |
| Last member | Source has one guest | No data changes | Explain that the household cannot be left empty |
| Invalid target | Same household, missing guest/target, target at limit, or a target person whose name reads the same as the guest's (DW-111, added 2026-12-04) | No data changes | Show a safe validation message |
| Stale/replayed request | Revision/profile changed, or confirmation was already used | Stale confirmation is refused; replay of the same successful submission is idempotent | Ask couple to reopen confirmation |
| Duplicate payment text | New effective source/target messages collide with each other or another household | No data changes | Identify the conflicting household and keep confirmation available |

## Code Map

- `wedding/services/removals.py::remove_invitation` -- closest atomic, couple-only member mutation pattern; reuse locking, revision/profile validation, and submission replay conventions, but do not reuse its delete behavior.
- `wedding/services/households.py::profile_version`, `_record_submission` -- bind confirmation to reviewed roster and use the shared one-time write record.
- `wedding/services/payment_messages.py::ensure_unique_payment_message`, `wedding/rules/households.py::payment_message` -- preserve customized messages and check both resulting household messages against each other and all other households.
- `dashboard/removals.py` and `dashboard/templates/dashboard/household_removal.html` -- signed confirmation/POST handling pattern; build a separate tier-2 move confirmation without typed `FJERN`.
- `dashboard/urls.py`, `dashboard/templates/dashboard/household.html`, `dashboard/templates/dashboard/_household_person_fields.html` -- household routes, action placement and person row.
- `tests/test_household_removals.py`, `tests/test_admin_household_details.py`, `tests/test_admin_household_edit.py` -- fixtures, access rules, stale confirmation and household actions.
- `wedding/models.py` -- `PersonAnswer` is per guest; `HouseholdAnswer`, `PaymentReport` and `Payment` are household-level; `Allergy`/`Consent` belong to the guest and must survive.
- `.docs/implementation-artifacts/deferred-work.md` -- recheck conflict wording when a revision changes from a move rather than a newly sent answer.

## Tasks & Acceptance

**Execution:**
- [x] Add an atomic `move_guest` service with couple authorization, idempotency, source/target validation, guest-answer reset, both revisions, and duplicate-message checks.
- [x] Add a signed, CSRF-protected tier-2 confirmation and household UI action; preserve a normal form submission without JavaScript.
- [x] Add service and HTTP tests for retention, answer clearing, all failure cases, stale/replay behavior, and helper denial.
- [x] Review the guest conflict notice for a revision changed by moving, then run the full suite and style checks.

**Acceptance Criteria:**
- Given a guest on a household page, when the couple confirms moving them to another household, then the same guest and personal link move; the guest's attendance answer is cleared; consent and allergies remain; and both household revisions increase once.
- Given the source household's last guest, when a move is attempted, then it is refused without mutation and explains that the household must be edited or removed instead.
- Given a target at the household size limit, a target with a person whose name reads the same as the moved guest's (added 2026-12-04, DW-111), a stale confirmation, a helper actor, or a duplicate effective payment message, when the move is attempted, then it is refused without changing either household.
- Given a destination with an existing answer or either household with payment history, when a guest moves, then other household answers and household-level payment/report records stay with their household.
- Given a successful confirmation POST repeated with its submission id, when replayed, then it does not move or revise the guest again.

## Implementation Notes

- Decisions from repository evidence: existing target answers and household-bound payments/reports remain attached; a guest without a `PersonAnswer` simply has none to clear. Preserve stored payment overrides on both households.
- Added `GUEST_MOVED` submission records and source/target IDs in migrations 0021–0022 for scoped replay and conflict messaging.
- Confirmation displays both household names from the signed review payload; this lets the couple verify destination before moving.

## Design Notes

A move changes membership and derived totals, so use the protection-tier-2 confirmation pattern (explicit consequence and safe cancel) without the typed word required by the tier-3 delete flow. The moved person is unanswered as an individual; existing answers from other members remain intact.

## Verification

**Commands:**
- `uv run pytest tests/test_guest_moves.py tests/test_admin_household_details.py` -- move rules and HTTP flow pass.
- `uv run pytest` -- full suite passes (1,922 tests).
- `uv run ruff check .` and `uv run djlint --check .` -- checks pass.

**Manual checks:** The admin URL redirected to the sign-in page in the local browser, so the authenticated layout, keyboard path and JavaScript-disabled flow were not manually exercised. HTTP tests verify couple-only access, CSRF-protected POST, confirmation content, destination redirect and success feedback.

## Code review — 2026-11-29

Reviewed implementation at `abebc12`. AC numbers follow the order above.

| Acceptance criterion | Evidence and verdict |
| --- | --- |
| 1. Move/reset/retain; both revisions | `wedding/services/moves.py::move_guest` moves the existing row atomically and deletes only its PersonAnswer. `test_move_keeps_guest_owned_and_household_owned_data_and_replays_once` asserts both revisions, same code and retained consent/allergy. |
| 2. Last member | The service returns an explanatory refusal before any write; `test_invalid_moves_and_helper_leave_households_unchanged` covers the guard. |
| 3. Capacity, stale confirmation, helper and duplicate message | Guards precede writes. The service tests cover size, stale profile, third-household and equal source/target message collisions. HTTP tests cover role and CSRF; the stale/collision error display was not exercised in the browser. |
| 4. Keep other answers and household payments | The retention test checks both HouseholdAnswer rows, the destination PersonAnswer and the source ledger/report. Target-side payment/report and an unaffected source PersonAnswer are not asserted explicitly. |
| 5. Repeated confirmation | Service replay preserves the move and revisions in the retention test. The HTTP view returns 404 for that same POST because its source-membership lookup runs before the replay branch. |

- [x] **P1, RSVP follow-up.** Done 2026-12-03 in [the follow-up](spec-8-1-6-2-move-replay-and-follow-up.md): a replay redirects to the destination with an info notice. Have the real confirmation endpoint return the completed result on replay, even though the guest is no longer in the source household. Assert destination, single submission and unchanged revisions in a request test. `dashboard/moves.py::move_guest_view`.
- [x] **P1, admin follow-up.** Done 2026-12-03 in [the follow-up](spec-8-1-6-2-move-replay-and-follow-up.md): `GUEST_MOVED` reopens the destination's «Ikke svart»; the source gets no new event. A move can leave the destination with a newly unanswered member while its Needs attention item stays handled. Verify both households against the underlying answer and attention rules. See Story 6.2 and `Submission.GUEST_MOVED`.
- [x] **DW-111, same name in the target.** Done 2026-12-04 in [the follow-up](spec-8-1-move-refuses-same-name.md): the service and the choice step refuse a guest whose name reads the same as someone in the target; the choice step also refuses a full target before the confirmation. Checked in Edge (MT-132).

**Browser check.** At 360 × 560 in Edge with an authenticated fictional couple and JavaScript disabled, selected a destination, opened and confirmed the move using keyboard activation, and read the destination success notice. The rejection messages still lack browser evidence.

- [x] **P2, confirmation accessibility.** Focus part done 2026-12-03 in [the follow-up](spec-8-1-6-2-move-replay-and-follow-up.md) and checked in Edge (MT-127); the page stays a full-page confirmation for now, and the JavaScript dialog is routed to the pretest polish story (deferred-work). The documented tier-2 dialog for moving a guest is a separate confirmation page in both modes. Verify and restore the safe-action focus on opening, focus return on cancellation and focus on the announced result as required by the Epic 8 context. Keep the full-page JavaScript-disabled path verified above.
