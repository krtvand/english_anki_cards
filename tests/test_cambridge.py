"""Reading Cambridge pages: the pure parser, on real pages saved (trimmed) as fixtures.
A failing test here usually means Cambridge changed its layout."""

from pathlib import Path

from anki_notes.adapters import CAMBRIDGE_URL, is_front_page, cambridge_slug, parse_cambridge
from anki_notes.ports import DictionaryEntry

PAGES = Path(__file__).parent / "fixtures" / "cambridge"


def parse(page: str) -> DictionaryEntry | None:
    return parse_cambridge((PAGES / f"{page}.html").read_text(encoding="utf-8"))


def test_us_ipa_comes_from_the_cambridge_english_dictionary_not_the_american_one():
    assert parse("daughter") == DictionaryEntry("daughter", ("ˈdɑː.t̬ɚ",))


def test_an_inflected_form_gives_the_lemma_cambridge_redirected_to():
    # `oldest` redirects to `old`, which has three entries all pronounced oʊld.
    assert parse("old") == DictionaryEntry("old", ("oʊld",))


def test_a_form_with_its_own_entry_gives_that_entry():
    assert parse("went") == DictionaryEntry("went", ("went",))


def test_several_us_variants_are_all_given_first_one_first():
    assert parse("either") == DictionaryEntry("either", ("ˈiː.ðɚ", "ˈaɪ.ðɚ"))


def test_a_phrasal_verb_page_has_a_headword_but_no_pronunciation():
    assert parse("head-out-of") == DictionaryEntry("head out of something", ())


def test_a_page_without_a_dictionary_block_is_not_an_entry_page():
    # The front page Cambridge redirects unknown words to; a layout change would look the same.
    assert parse("no-entry") is None


def test_markup_inside_the_ipa_is_dropped():
    page = (
        '<div class="pr dictionary"><span class="hw dhw">car</span>'
        '<span class="us dpron-i "><span class="region dreg">us</span>'
        '<span class="pron dpron">/<span class="ipa dipa">kɑː<span class="sp dsp">r</span></span>/</span></span></div>'
    )
    assert parse_cambridge(page) == DictionaryEntry("car", ("kɑːr",))


def test_a_word_becomes_a_url_slug():
    assert cambridge_slug("Heading Out") == "heading-out"
    assert cambridge_slug("café") == "caf%C3%A9"


def test_a_redirect_to_the_front_or_spellcheck_page_means_no_entry_but_an_entry_page_does_not():
    assert is_front_page("https://dictionary.cambridge.org/us/dictionary/english/", CAMBRIDGE_URL)
    assert is_front_page("https://dictionary.cambridge.org/us/spellcheck/english/?q=xqzzyv", CAMBRIDGE_URL)
    assert not is_front_page("https://dictionary.cambridge.org/us/dictionary/english/old?q=oldest", CAMBRIDGE_URL)
