---
title: 'Scroll hint: slow bob until the guest scrolls'
type: 'feature'
created: '2026-12-06'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** After [spec-brukertest-familie-2026-12-06](spec-brukertest-familie-2026-12-06.md) was deployed, Rikke wrote (2026-12-06): «pilen beveger seg ikke på mobil, og på pc gjør den bare tre raske bevegelser så gir seg». On a PC the three short bobs (about 4s, built to stay under WCAG 2.2.2's 5s) were too little and too fast.

**Approach:** Rikke watched two videos. She chose E: the arrow bobs slowly (2s per bob, 12px, starting after 0.6s) and keeps bobbing until the guest scrolls. When the guest scrolls, the hint fades out, which stops the motion. It never moves under `prefers-reduced-motion: reduce`. She accepts that the arrow moves for more than 5s, because scrolling hides it (WCAG 2.2.2 allows «hide» as the mechanism). The front page keeps having no JavaScript (AD-15, Story 1.5), so the fade is a CSS scroll-driven animation, `animation-timeline: scroll()`, inside `@supports`. A browser without it just keeps the slow bob.

Not settled yet: why the arrow does not move on Rikke's phone. The likely cause is that «Reduser bevegelse» / «Fjern animasjoner» is on, and then standing still is correct. She has been asked to check. If the setting is off, it needs its own debugging.

</frozen-after-approval>

## Implementation Notes
