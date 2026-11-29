"""Keep allergy information withdrawn after the draft was opened out of the RSVP flow."""

from dataclasses import replace

from wedding.models import Household
from wedding.rsvp.draft import Draft
from wedding.selectors import withdrawn_guest_ids_since


def clear_withdrawn_allergies(draft: Draft, household: Household) -> Draft:
    """AD-18: remove stale data for withdrawn people while keeping other draft answers."""
    candidates = set(draft.alg) | set(draft.cons) | set(draft.conf) | set(draft.long)
    if not candidates:
        return draft
    removed = withdrawn_guest_ids_since(household, draft.rev) & candidates
    if not removed:
        return draft
    return replace(
        draft,
        alg={guest_id: entry for guest_id, entry in draft.alg.items() if guest_id not in removed},
        cons={
            guest_id: consent for guest_id, consent in draft.cons.items() if guest_id not in removed
        },
        conf=[guest_id for guest_id in draft.conf if guest_id not in removed],
        long=[guest_id for guest_id in draft.long if guest_id not in removed],
    )
