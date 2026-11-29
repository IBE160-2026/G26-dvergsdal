---
title: 'Read more inside the form and the leave warning'
type: 'feature'
created: '2026-11-29'
status: 'in-review'
---

## Implementation Notes

- Cabin information expands in place with the browser's details element.
- The guest can explicitly leave from every RSVP step and the review page. The modal focuses the stay control. Escape leaves the form intact. Confirming posts to the current step, preserves the entered draft with the current validation rules and returns to the invitation without submitting an RSVP.
- Without JavaScript the exit button submits the same draft-preserving action directly. Step navigation and the privacy button are outside the exit handler.
- The browser provides no reliable distinction between closing a tab and a toolbar reload in its `beforeunload` event. The application uses a dialog for explicit exits to preserve the ordinary reload behavior specified in FR-78.
- Back saves edits before opening the previous step. Leaving a fresh, untouched invitation form skips the dialog and creates no draft. The browser autosaves changes on steps without editable allergy fields to the existing draft cookie. Reload restores completed saves. An immediate reload, an offline request, or the allergy step's unsubmitted edits can still lose this page's latest changes. The allergy step uses an explicit form submission for its draft updates.

## Verification

- An HTTP test posts an incomplete step and checks that the invitation opens and the partial answer stays in the draft.
- Edge at 360 × 560 opened the dialog, focused the stay button, closed it on Escape and preserved the partial answer on exit and return.
- Real iOS Safari and Messenger validation remains open.
