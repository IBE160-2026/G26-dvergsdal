"""Mark follow-up items handled, or undo a particular mark (FR-56, AD-19)."""

from datetime import datetime

from django.db import transaction
from django.utils import timezone

from wedding.actors import Actor
from wedding.models import AttentionMark, Guest, Household
from wedding.rules.attention import ATTENTION_KINDS, MISSING_ALLERGY, AttentionItem, is_handled
from wedding.services.exceptions import InvalidAttentionMark
from wedding.services.permissions import require_couple


def _subject(kind: str, subject_id: int) -> dict[str, str | int]:
    if kind not in ATTENTION_KINDS:
        raise InvalidAttentionMark()
    fk = "guest_id" if kind == MISSING_ALLERGY else "household_id"
    return {"kind": kind, fk: subject_id}


@transaction.atomic
def mark_attention(actor: Actor, item: AttentionItem) -> datetime:
    """Handle the supplied item without replacing a mark for the same or a later event."""
    require_couple(actor)
    where = _subject(item.kind, item.subject_id)
    mark = AttentionMark.objects.filter(**where).first()
    if mark is not None and is_handled(item, mark.handled_at):
        return mark.handled_at
    subject = Guest if item.kind == MISSING_ALLERGY else Household
    if not subject.objects.filter(pk=item.subject_id).exists():
        raise InvalidAttentionMark()
    handled_at = timezone.now()
    if item.event_at is not None:
        handled_at = max(handled_at, item.event_at)
    if mark is None:
        AttentionMark.objects.create(**where, handled_at=handled_at)
    else:
        mark.handled_at = handled_at
        mark.save(update_fields=["handled_at"])
    return handled_at


@transaction.atomic
def unmark_attention(actor: Actor, kind: str, subject_id: int, *, handled_at: datetime) -> bool:
    """Undo only the identified mark, preserving any later handling from another page."""
    require_couple(actor)
    deleted, _ = AttentionMark.objects.filter(
        **_subject(kind, subject_id), handled_at=handled_at
    ).delete()
    return bool(deleted)
