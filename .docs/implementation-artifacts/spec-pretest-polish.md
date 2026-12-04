# Pretest story — polish and device checks

**Status** Planned before the local usability test, following Rikke’s decision on 27 November. The test uses fictional data on Rikke’s machine. This story covers NFR-5, NFR-6, the existing DESIGN.md and EXPERIENCE.md requirements, and the Epic 1–3 retrospective actions.

## Acceptance and verification

- [ ] Apply approved polish and run Impeccable `critique` and `audit` on the invitation, RSVP and admin views. Use the existing UX specifications as the design source. Record findings in this story or link another owning story. Route proposals that depart from DESIGN.md to Rikke before implementation.
- [ ] Run the key guest flows at default and enlarged text, narrow widths and dark forced colors. Recheck MT-11 and the affected form-component checks. Preserve keyboard focus, labels, visible notices and empty states.
- [ ] Use the owning stories’ device checks for the paper fallback (1.4b), payment copy announcement (2.7) and draft recovery in Safari and Messenger (2.9). Record device, browser, assistive technology and outcome in the manual test plan. Read proposed guest/admin copy with the person responsible for that copy.
- [ ] Verify the first part of the guest session locally with fictional data. Only revisit the low-impact Back/fragment/Draft offer items in Stories 2.1, 2.2 and 2.9 if participants encounter those symptoms.
- [ ] Use the ordering in [deferred-work.md](deferred-work.md) for privacy, security, RSVP and payment defects that should be addressed before the usability test. Keep production TLS, logging and real social previews in the separate [hosting story](spec-hosting-and-launch-verification.md).

## Follow-up from deferred work · 2026-11-29

- [ ] **Before local user testing · P2.** Remeasure the already implemented front page in MT-11 at 360 × 560 and 320 × 568. [DW-26](deferred-work.md#dw-26) Measured again 2026-12-04 ([pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md), MT-11): 360 × 560 passes (552 px); 320 × 568 fails (578 px, the place line wraps), a question for Rikke in issues.md.
- [x] **Before local user testing · P2.** Apply the approved white circle behind programme icons under forced colors; verify with dark forced-color simulation and a real contrast theme. [DW-27](deferred-work.md#dw-27) Done 2026-12-04 in [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md); seen in Edge with emulated dark forced colours, the real Windows contrast theme is MT-2 for Rikke.
- [x] **Before local user testing · P2.** Convert the three permitted px width breakpoints to em and remove their test exceptions after checking default and 20px text. [DW-29](deferred-work.md#dw-29) Done 2026-12-04 in [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md).
- [x] **Before local user testing · P2.** Map RSVP raw spacing values to existing DESIGN.md tokens where applicable. [DW-34](deferred-work.md#dw-34) Done 2026-12-04 in [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md).
- [x] **Before local user testing · P2.** Run Impeccable critique and audit against existing DESIGN.md and EXPERIENCE.md on the guest, RSVP and admin surfaces. Verify the narrow-width and 400px-height behavior. Record any design departures as proposals for Rikke. [DW-68](deferred-work.md#dw-68) (done 2026-12-04: [report](spec-impeccable-critique-audit.md); the fixes are the entries below)
- [x] **Before local user testing · P2.** Remove doubled punctuation from count headings, preserving the payment and hike categories and the suggested copy review. [DW-77](deferred-work.md#dw-77) Done 2026-12-04 in [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md).
- [x] **Before local user testing · P2.** Use a visible target for household-row links at both viewport sizes, with Story 8.5. Review the allergy navigation link’s treatment and muted note contrast. [DW-81](deferred-work.md#dw-81) Done 2026-12-04 in [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md).

## Follow-up from the Impeccable critique and audit · 2026-12-04

Found in [the critique and audit](spec-impeccable-critique-audit.md). All are inside DESIGN.md and EXPERIENCE.md; DW-101 and DW-102 wait for Rikke's answer in issues.md.

- [x] **P1.** Payment report form: the radio group as a `fieldset` with the question as `legend`. [DW-89](deferred-work.md#dw-89) Done 2026-12-04 in [part 1](spec-pretest-polish-payment-form-and-focus.md).
- [x] **P2.** Payment report form: DESIGN.md's choice control for the radios, no label colons, `inputmode="numeric"` on the amount, and a button that fits at 180 CSS px. [DW-90](deferred-work.md#dw-90), [DW-91](deferred-work.md#dw-91), [DW-92](deferred-work.md#dw-92), [DW-93](deferred-work.md#dw-93) Done 2026-12-04 in [part 1](spec-pretest-polish-payment-form-and-focus.md).
- [x] **P2.** A focus ring that stays inside the date field in Edge. [DW-94](deferred-work.md#dw-94) Done 2026-12-04 in [part 1](spec-pretest-polish-payment-form-and-focus.md).
- [x] **P3.** The closing line on the payment page, the withdrawal group on the receipt, the admin nav width on PC, the gap under «Kopier lenke», `text-wrap: pretty` and the missing components on `/stil/`. [DW-95](deferred-work.md#dw-95) to [DW-100](deferred-work.md#dw-100) Done 2026-12-04 in [part 1](spec-pretest-polish-payment-form-and-focus.md).
- [x] **Tier-2 dialogs (5.2 and 8.1/6.2 follow-ups) and the 5.3 P3 sort case.** Registering a payment, undoing an older payment and moving a guest open as modal dialogs with JavaScript and stay pages without it; focus starts on «Avbryt», returns to the trigger and lands on the result. Done 2026-12-04 in [part 3](spec-pretest-polish-tier-2-dialogs.md) (MT-131).
- [ ] **Rikke.** Shorter allergy step and the PC search button. [DW-101](deferred-work.md#dw-101), [DW-102](deferred-work.md#dw-102)
