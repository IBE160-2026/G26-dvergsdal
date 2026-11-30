---
title: 'Story 7.1: The privacy page'
type: 'feature'
created: '2026-11-29'
status: 'done'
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

## Review 2026-11-29

Gjennomgått mot Story 7.1 i [epics.md](../planning-artifacts/epics.md), i kriterienes rekkefølge.

| AC | Resultat | Grunnlag |
|---|---|---|
| 1. Innganger og fem deler | Oppfylt i kode og stikkprøver | `guests/templates/guests/privacy_page.html` bruker informasjonsrammen med fem seksjoner. Fellesbunnen i `wedding/templates/wedding/components/footer-band.html` lenker til riktig rute med gyldig kode, og privat-invitasjonen lenker til den offentlige ruta. `test_guest_footers_open_the_same_qualified_privacy_page` dekker forsiden, de tre infosidene og kvitteringen. |
| 2. Innhold, tilgang, rettigheter og kontakt | Delvis oppfylt | Malen omtaler formål, behandlingsgrunnlag, kontaktdata, felles ansvar, hjelpere, kjøkkenet, rettigheter, kontakt, slettefrist og klage. `test_the_invitation_page_has_context_and_only_the_configured_back_links` dekker sentrale ordlyder og klagelenken. Se P1 og P2 nedenfor. |
| 3. Offentlig visning | Oppfylt | Den kodefrie greina i `guests/privacy.py` leser ingen husstand. `test_the_public_page_explains_the_policy_without_household_access` sjekker null databasespørringer, fem overskrifter, cache og at navn, sted, telefoner og gjestekode er utelatt. |
| 4. Lagre før visning og gå tilbake | Oppfylt for knappen i samtykkeblokken | `test_consent_button_saves_a_draft_and_opens_privacy_without_validating` verifiserer 303, kladd uten fullført steg, riktige verdier i feltene etter retur og uendret database. Begge returvariantene er testet. Bunnlenken har egen oppfølging i Story 7.3. |

- **P1 – kladd med allergiopplysninger.** Personvernteksten sier «midlertidig» om informasjonskapselen. Den bør opplyse om at usendte allergifelter kan ligge der uten avgitt samtykke, og at `wedding/rsvp/draft.py` tillater en kladd i opptil 90 dager. Legg begge opplysningene inn i testen av personvernteksten før bruk med ekte data.
- **P2 – opplysninger om produksjonsdrift.** Teksten sier at opplysninger lagres i EU/EØS og at sikkerhetskopier beholdes i høyst 30 dager. PRD § 3.2 legger valg av vert og backupoppsett til produksjonsfasen. Bekreft disse driftsforutsetningene samt rutinen for å be kjøkkenet slette en delt kopi før ekte invitasjoner sendes.

De ti testtilfellene i `tests/test_privacy_page.py` bestod. Edge 158 viste den private personvernsiden uten vannrett rulling i 360 × 560, 320 × 568 og 180 × 320 CSS-piksler. Skjermleser og mobilnettleser gjenstår.

## Follow-up from deferred work · 2026-11-29

- [x] **Before local user testing · P1.** *(Done 2026-11-30 in [spec-7-1-privacy-page-explains-the-draft.md](spec-7-1-privacy-page-explains-the-draft.md).)* Explain that the browser draft may contain unsent allergy answers even without consent, the 90-day maximum, and how clearing/submitting the draft changes retention. Match the actual cookie and database behavior together with Story 7.3 changes. [DW-47](deferred-work.md#dw-47)
- [ ] **Before sharing real data · P1.** Document the minimum allergy details needed by Hardingasete and agree on access, transfer and deletion before any handoff. Keep the existing consent gate; a print/export feature is a separate decision and does not follow from this task. [DW-82](deferred-work.md#dw-82)
- [ ] **Cross-reference.** Coordinate draft wording with Story 7.3 and the minimum-data handoff with the consent-gated allergy list in Story 3.4.
