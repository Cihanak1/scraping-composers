"""Property checks for the text parsers used by the source adapters."""

from datetime import date
from html import escape

from composer_schema.premiere import date_parts
from composer_scrapers.baerenreiter.instrumentation import parse_detail, parse_part, string_section
from composer_scrapers.harmoniamundi.contents import fold, parse_contents
from composer_scrapers.roh import text as roh
from composer_scrapers.wienerphil.performances import concerts, programme
from hypothesis import example, given
from hypothesis import strategies as st


@given(st.text())
def test_roh_text_parsers_accept_arbitrary_html(value: str) -> None:
    roh.text(value)
    roh.lines(value)
    roh.pairs(value)
    roh.rows(value)
    roh.credit(value)


@given(st.text())
def test_baerenreiter_parsers_accept_arbitrary_text(value: str) -> None:
    parse_part(value)
    parse_detail(value)
    string_section(value)


@given(st.text())
def test_harmoniamundi_contents_and_fold(value: str) -> None:
    parse_contents(value)
    key = fold(value)
    assert fold(key) == key


def _concert_fragment(value: str) -> str:
    return f'<div class="event-module" data-date="{escape(value)}"><h2><a href="/en/konzerte/concert/42/">'


@given(st.text())
@example("not a date")
@example("2026-02-30")
def test_wienerphil_emits_only_valid_iso_dates(value: str) -> None:
    for concert in concerts(_concert_fragment(value), set()):
        assert date_parts(concert.date) is not None
        assert date.fromisoformat(concert.date).isoformat() == concert.date


@given(st.dates())
def test_wienerphil_preserves_valid_dates(value: date) -> None:
    result = list(concerts(_concert_fragment(value.isoformat()), set()))
    assert [concert.date for concert in result] == [value.isoformat()]


@given(st.text(), st.text())
def test_wienerphil_programme_accepts_arbitrary_slots(composers: str, works: str) -> None:
    programme(composers, works, set())
