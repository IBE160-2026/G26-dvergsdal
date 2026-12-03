"""The notice after a refused send, with what differs (Story 4.2; FR-38, AD-9, AD-18, UX-DR28).

Story 2.6c refused the send (AD-9) and said only who sent and when. Now the
notice also lists what differs between the guest's draft and the stored answer
(`answer_differences`), one line per difference, in the words the check page
uses. The list compares with the current stored answer only: there is no
history of earlier revisions (AD-4). Consent «Ja» is never carried across a
revision (AD-18), so the closing sentence says it must be given again.

Story 4.2 follow-up (DW-56, AD-9): a consent withdrawal, a consent the couple
registers, an added guest, a move and a removal also raise the household's
revision. The notice names the sender and time only while the stored answer's
`revision` is still the household's revision, that is, when the last change
was that send. Otherwise, and for an answer sent before the field existed, it
says the household changed after the guest began, and the difference lines
name no sender: they compare with «svaret som er lagret».
"""

from collections.abc import Sequence
from dataclasses import dataclass, field

from django.utils import dateformat, timezone

from wedding.actors import Actor, GuestActor
from wedding.models import Household
from wedding.rsvp.steps import HIKE, MEALS
from wedding.rsvp.summary import day_names
from wedding.rsvp.text import join_words
from wedding.rules import differences as diff
from wedding.rules.answer import Answer
from wedding.rules.days import MEAL_KEYS, WHOLE_WEEKEND
from wedding.selectors import household_answer, sent_answer

NOT_SENT = "Svaret ble ikke sendt, fordi "
SAME = "Det du har fylt ut, er likt det som er sendt."
CLOSING = "Se over svaret og send det på nytt. Samtykke til å lagre allergier må gis på nytt."


@dataclass(frozen=True)
class Notice:
    """UX-DR52, FR-38: a notice: `text`, the `items` listed under it, an `after` paragraph.

    A refused send is an error; a conflict is a warning (the answer is not lost).
    """

    text: str
    items: Sequence[str] = field(default_factory=list)
    after: str = ""
    variant: str = "error"


def _attendance(coming: bool | None) -> str:
    if coming is None:
        return "ikke svart"
    return "kommer" if coming else "kommer ikke"


def _days(days: frozenset[str]) -> str:
    return "hele helgen" if days == WHOLE_WEEKEND else day_names(days)


def _meals(chosen: frozenset[str]) -> str:
    names = [MEALS[meal].name.lower() for meal in MEAL_KEYS if meal in chosen]
    return join_words(names) if names else "ingen måltider"


def _hike(choice: str) -> str:
    return HIKE[choice].lower() if choice else "ikke oppgitt"


def _cabin(stays: bool) -> str:
    return "hytte hele helgen" if stays else "overnatter ikke"


_WORDS = {
    diff.ATTENDANCE: _attendance,
    diff.DAYS: _days,
    diff.CABIN: _cabin,
    diff.MEALS: _meals,
    diff.HIKE: _hike,
}


def _line(difference: diff.Difference, name: str, sender: str | None) -> str:
    """FR-38: «<name>: du svarte <mine>, <sender> sendte <sent>»; allergies name the topic only.

    DW-56: with no `sender` (the last change was not a send) the line compares with
    «svaret som er lagret» instead, so nobody is blamed for a change they did not make.
    """
    if difference.topic == diff.ALLERGIES:
        if sender is None:
            return f"{name}: allergier og matbehov er ikke de samme som i svaret som er lagret"
        return f"{name}: du og {sender} har ulike opplysninger om allergier og matbehov"
    words = _WORDS[difference.topic]
    if sender is None:
        return (
            f"{name}: du svarte {words(difference.mine)}, "
            f"svaret som er lagret, sier {words(difference.sent)}"
        )
    return f"{name}: du svarte {words(difference.mine)}, {sender} sendte {words(difference.sent)}"


def conflict_notice(
    actor: Actor,
    mine: Answer,
    members: Sequence[tuple[int, str]],
    household: Household | None = None,
) -> Notice:
    """FR-38, AD-9, AD-18: why the send was refused, who sent when, and what differs.

    `mine` is the open form's answer as an `Answer`. A stored answer names its
    author and time (Oslo time) and lists the differences, whether a guest or
    the couple had the form open. A first-answer race has no previous sender
    and gets the generic sentence. The sender is named only when the stored
    answer's `revision` is the household's current revision (DW-56); the
    revision is re-read, since `target` may be stale.
    """
    target = actor.household if isinstance(actor, GuestActor) else household
    stored = household_answer(target) if target is not None else None
    if stored is None:
        generic = NOT_SENT + "svaret for husstanden er endret etter at du begynte."
        return Notice(generic, after=CLOSING, variant="warning")
    current = Household.objects.filter(pk=target.pk).values_list("revision", flat=True).first()
    sender = None
    if stored.revision is not None and stored.revision == current:
        sender = stored.sent_by_name
        local = timezone.localtime(stored.sent_at)
        text = (
            f"{NOT_SENT}{stored.sent_by_name} sendte et svar for husstanden "
            f"{dateformat.format(local, 'l j. F Y')} kl. {dateformat.format(local, 'H:i')} "
            "etter at du begynte."
        )
    else:
        text = f"{NOT_SENT}husstanden er endret etter at du begynte."
    found = diff.answer_differences(mine, sent_answer(target))
    if not found:
        return Notice(f"{text} {SAME}", after=CLOSING, variant="warning")
    names = dict(members)
    items = [_line(d, names.get(d.guest_id, "en gjest"), sender) for d in found]
    return Notice(text, items, CLOSING, "warning")
