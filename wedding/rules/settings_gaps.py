"""What is still unfilled in the settings (FR-64, Story 4.5 follow-up).

A fresh `migrate` makes the settings row with placeholders: all prices 0 kr and
no phone numbers, Vipps number or account number. A guest would then see
«0 kr» and a payment page without a number to pay to. Oversikt lists what is
still missing so the couple fills it in before the first invitation goes out.
"""

from wedding.rules.contacts import tel_number

PRICES = "Prisene (alle står på 0 kr)"
PHONES = "Telefonnummer til begge kontaktpersonene"
PAYMENT = "Vipps-nummer eller kontonummer"


def settings_gaps(
    prices: tuple[int, ...], phones: tuple[str, ...], vipps_number: str, account_number: str
) -> list[str]:
    """The names of the settings that still look unfilled, in the order of the settings page.

    Prices count as unfilled only when every one is 0, because 0 kr can be right
    for a single item. A payment detail counts as unfilled when blank, a phone number
    when the footer cannot dial it (no digit, DW-22), because that contact is then left
    out of every guest page.
    """
    gaps = []
    if all(price == 0 for price in prices):
        gaps.append(PRICES)
    if any(not tel_number(phone) for phone in phones):
        gaps.append(PHONES)
    if not vipps_number.strip() and not account_number.strip():
        gaps.append(PAYMENT)
    return gaps
