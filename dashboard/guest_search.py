"""Find guests by partial name in the facts already loaded for Gjester (FR-51, UX-DR42)."""

from collections.abc import Sequence
from dataclasses import dataclass
from unicodedata import normalize

from dashboard.selectors import GuestNames
from wedding.rules.summary import GuestFacts


@dataclass(frozen=True)
class GuestSearchRow:
    guest_id: int
    name: str
    household_id: int
    household_name: str
    answered: bool


def guest_search_context(
    query: str, facts: Sequence[GuestFacts], names: GuestNames
) -> dict[str, object]:
    """Search the already loaded guest names using Unicode case folding."""
    query = query.strip()[:100]
    if not query:
        return {"search_query": ""}
    needle = normalize("NFC", query).casefold()
    results = [
        GuestSearchRow(
            guest.guest_id,
            names.guests[guest.guest_id],
            guest.household_id,
            names.households[guest.household_id],
            guest.coming is not None,
        )
        for guest in facts
        if needle in normalize("NFC", names.guests[guest.guest_id]).casefold()
    ]
    results.sort(key=lambda row: (row.name.casefold(), row.guest_id))
    return {
        "search_query": query,
        "search_results": results,
        "search_message": f"{len(results)} treff" if results else "Fant ingen med det navnet.",
    }
