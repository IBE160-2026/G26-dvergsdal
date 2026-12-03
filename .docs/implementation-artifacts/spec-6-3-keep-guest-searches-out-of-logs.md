---
title: 'Story 6.3 follow-up: keep guest searches out of the logs'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
context:
  - '{project-root}/.docs/implementation-artifacts/spec-6-3-find-a-guest-and-copy-their-link.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The guest search on Gjester (Story 6.3) sends the searched name as `?q=` in the URL. The development server's request line (`"GET /admin/gjester/?q=Synne HTTP/1.1" 200`) passes through `MaskLinkCodes`, which masks link codes but keeps `/admin/` paths and their query strings readable, so a guest's name ends up in the log. This is the open P1 finding in the 6.3 acceptance review (NFR-4, AD-15).

**Approach:** Extend `mask_link_codes` in `config/logging_filters.py` so the value of every `q` parameter becomes `[search]`, both written plain (`?q=…`, `&q=…`) and percent-encoded inside another parameter (`next=%2Fadmin%2Fgjester%2F%3Fq%3D…`). Test it in `tests/test_log_masking.py`, as a unit and through the configured handlers. The host's own access log is out of scope. It is still covered by the hosting story ([DW-05](deferred-work.md#dw-05)).

</frozen-after-approval>

## Implementation Notes

- **Only `q`, not every query value.** All other GET parameters in the app are fixed tokens (`steg`, `fra`, `feil`, `sending`, `svar=lagret`, `lagret=ja`, `oppfolging=alle`, `betal=senere`, `next`), found with `grep request.GET` and the `*_QUERY` constants. They help when reading a log and do not reveal anything about a person. `q` is the only free text. The parameter names that are masked are kept in the constant `FREE_TEXT_PARAMS` next to `NOT_LINK_CODES`, so a later free-text field is added in one place.
- **Marker `[search]`**, not `[code]`: a reader of the log can see that a search was made, but not what was searched for. It is in English and ASCII like `[code]`, so it prints in any console encoding. An empty search (`?q=`) is left as it is, because there is nothing to hide.
- **The value ends** at `&`, whitespace, a quote, `#`, or an encoded `%26` (`&` inside `next`). A `+` or `%20` inside the name belongs to the value and is masked.
- Django's own `Not Found: …` and `Internal Server Error: …` lines use `request.path`, which has no query string. The development server's request line is therefore the place where the name appears, and it is what the end-to-end test drives.
- **Accepted gaps.** A double-encoded search (`%253Fq%253D…`) and a search printed as a dict (`<QueryDict: {'q': ['Synne']}>`) are not masked. Django's login redirect encodes `next` only once (`/admin/gjester/%3Fq%3DSynne`, tested), and no code here logs `request.GET`.
- Files: `config/logging_filters.py`, `tests/test_log_masking.py`, AD-15 in `ARCHITECTURE-SPINE.md`, and the P1 box in [spec 6.3](spec-6-3-find-a-guest-and-copy-their-link.md).

## Review Triage Log

Blind Hunter (one layer; the change is a regex and its tests, so the other layers were skipped), 9 findings:

- **medium, patched.** The P1 box in spec 6.3 was unticked and did not link here. Ticked, with a link to this spec and to the hosting story.
- **false.** "DW-05 does not cover search terms." The hosting story's own task (line 16) already says "Guest codes and guest search terms must stay out of logs".
- **low, patched.** The list of fixed parameters left out `fra`, `feil` and `sending`. Now complete in the code comment and the notes.
- **false.** "Status and verification are missing." They were still pending in this workflow. Added below.
- **low, patched.** The end-to-end test's docstring promised more than the client calls can prove. Reworded: the client calls show that Django's own loggers never write the query, and the server lines are logged by hand, as in the neighbouring tests.
- **low, patched.** The module docstring only spoke of link codes. The first line now names both. The function and filter names stay unchanged: renaming them would touch `LOGGING` and five test files for no gain to a user.
- **medium, patched.** AD-15 did not mention the search. The Logs rule now names `?q=` → `[search]`, also for the production access log.
- **low, recorded.** Double-encoded values and dict-printed searches leak. Recorded under Accepted gaps, because neither is produced by this app. The single-encoded `next` that Django actually writes is now tested.
- **low, patched in part.** A repeated `q` is now tested. A `;` after the value is masked along with the value, which errs on the safe side and is not tested.

## Verification

- `uv run pytest tests/test_log_masking.py tests/test_admin_routing.py tests/test_guest_privacy.py`: 160 passed before the review patches. After them, `tests/test_log_masking.py`: 62 passed.
- Mutation check: with the old `config/logging_filters.py`, 8 of the new tests fail.
- `uv run ruff format` and `uv run ruff check`: clean.
