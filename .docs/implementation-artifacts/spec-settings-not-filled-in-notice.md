# Notice on Oversikt while the settings are still placeholders

**Status** Done 2026-11-30. Follow-up to Story 4.5 (the couple's settings), found when Rikke first used the hosted site.

## Why

A fresh `migrate` makes the settings row with placeholders: all four prices 0 kr, no phone numbers, no Vipps number and no account number (`0003_settings_row`). On the first real deployment the RSVP form showed no prices and a total of «0 kr» even with every meal and the cabin ticked. Nothing told the couple that the settings were unfilled.

## Decision

Oversikt shows a warning at the top while anything is unfilled, with a link to Innstillinger for the couple. It lists what is missing: the prices (only when all four are 0, since a single free item can be right), the two phone numbers (FR-6), and Vipps number or account number (FR-64). It disappears as soon as they are filled in.

The RSVP form is **not** closed automatically while settings are unfilled. Closing it would change guest behaviour and could lock out a household for a reason the guest cannot see; the notice is enough because the couple opens the admin before sending any invitation. Revisit if a guest ever sees placeholder prices.

## Acceptance and verification

- [x] `wedding/rules/settings_gaps.py` is a pure rule with unit tests for each case.
- [x] A fresh database shows the notice and the link for the couple; the seeded settings show no notice (`tests/test_settings_gaps.py`).
- [x] The notice is a normal notice component (warning prefix and icon), not colour alone, and adds no heading, so the order of the panels is unchanged (`tests/test_admin_overview.py`).
- [ ] Look at it on a phone after deployment.
