---
title: 'Story 7.1: The privacy page'
type: 'feature'
created: '2026-11-29'
status: 'in-review'
route: 'dispatch'
baseline_commit: '98a3436ea0b8a522d0e73687ede83df5c2a008a3'
---

<frozen-after-approval reason="Story 7.1 in epics.md">

## Intent

A guest reads the privacy notice from any valid-link footer, from the public invitation fallback, or from the allergy-consent step. Keep unsent allergy fields in the existing browser draft before opening the notice from the step. Return to the exact step, including its review mode.

## Boundaries & Constraints

FR-66, NFR-3, UX-DR21 and UX-DR31. Reuse the guest information frame and describe the actual fields, access and planned retention. The public notice shows general information without guest or couple names, venue, contacts or a withdrawal list. It can be read without querying guest data. The withdrawal action itself belongs to Story 7.2.

</frozen-after-approval>

## Code Map

- `guests/privacy.py` renders the public notice and resolves the personal route using the usual guest-link rules. The return target is built from a known route and the fixed allergy-step and review flags.
- `guests/templates/guests/privacy_page.html` uses the existing info-page styles, valid-link nav and footer. The complaint link is a standalone navigation link with `noreferrer`.
- The guest mount supplies the personal privacy path to the allergy step. Its server POST merges what was entered, skips completion and returns a 303. The normal draft response writes the cookie and visit marker.

## Copy and Sources

- NFR-3 supplies the couple's bases and planned deletion by 31 August 2028. The 30-day backup limit is from PRD 3.2. The published app is intended to use EU/EEA hosting. The privacy notice describes the operational plan without implying that the Story 7.1 route implements deletion or production hosting.
- The copy distinguishes legitimate interest, documentation of consent and explicit consent for health-related information. [GDPR, Articles 6, 7, 9, 15–18, 21, 26 and 77](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/pdf), [Datatilsynet on legitimate interest](https://www.datatilsynet.no/rettigheter-og-plikter/virksomhetenes-plikter/om-behandlingsgrunnlag/nodvendig-for-a-ivareta-legitime-interesser---interesseavveiing/), [Datatilsynet on consent](https://www.datatilsynet.no/rettigheter-og-plikter/virksomhetenes-plikter/om-behandlingsgrunnlag/samtykke/)
- The complaint link points to Datatilsynet's official page. [Klage til Datatilsynet](https://www.datatilsynet.no/om-datatilsynet/kontakt-oss/klage-til-datatilsynet/)

## Verification

- `uv run pytest tests/test_privacy_page.py tests/test_rsvp_allergies.py tests/test_guest_privacy.py tests/test_private_invitation.py`

