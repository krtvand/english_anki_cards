"""`ipa`: the US pronunciation Cambridge gives for each word, through the dictionary port."""

from fakes import FakeAnki, FakeDictionary, FakeLauncher

from conftest import run

HEADER = ["english", "russian", "comment", "anki"]


def cambridge():
    return FakeDictionary(
        {
            "daughter": ("daughter", ["ˈdɑː.t̬ɚ"]),
            "oldest": ("old", ["oʊld"]),
            "either": ("either", ["ˈiː.ðɚ", "ˈaɪ.ðɚ"]),
            "heading out": ("head out of something", []),
        }
    )


def test_ipa_gives_each_word_its_headword_and_us_pronunciations_in_the_order_asked(make_sheet, anki):
    code, out = run(["ipa", "oldest", "daughter", "either"], make_sheet(HEADER), anki, dictionary=cambridge())

    assert code == 0
    assert out == {
        "words": [
            {"word": "oldest", "headword": "old", "us": ["oʊld"]},
            {"word": "daughter", "headword": "daughter", "us": ["ˈdɑː.t̬ɚ"]},
            {"word": "either", "headword": "either", "us": ["ˈiː.ðɚ", "ˈaɪ.ðɚ"]},
        ]
    }


def test_ipa_looks_each_distinct_word_up_once(make_sheet, anki):
    dictionary = cambridge()

    _, out = run(["ipa", "daughter", "oldest", "daughter"], make_sheet(HEADER), anki, dictionary=dictionary)

    assert [w["word"] for w in out["words"]] == ["daughter", "oldest"]
    assert dictionary.lookups == ["daughter", "oldest"]


def test_a_word_cambridge_has_no_entry_or_no_pronunciation_for_is_not_an_error(make_sheet, anki):
    code, out = run(["ipa", "xqzzyv", "heading out"], make_sheet(HEADER), anki, dictionary=cambridge())

    assert code == 0
    assert out == {
        "words": [
            {"word": "xqzzyv", "headword": "", "us": []},
            {"word": "heading out", "headword": "head out of something", "us": []},
        ]
    }


def test_a_failed_lookup_is_a_json_error(make_sheet, anki):
    dictionary = cambridge()
    dictionary.failing = True

    code, out = run(["ipa", "daughter"], make_sheet(HEADER), anki, dictionary=dictionary)

    assert code == 1
    assert set(out) == {"error"} and "daughter" in out["error"]


def test_ipa_needs_at_least_one_word(make_sheet, anki):
    code, out = run(["ipa"], make_sheet(HEADER), anki, dictionary=cambridge())

    assert code == 1
    assert set(out) == {"error"}


def test_ipa_touches_neither_the_sheet_nor_anki(make_sheet):
    sheet = make_sheet()  # an empty Sheet: reading it would be an error
    launcher = FakeLauncher()

    code, _ = run(["ipa", "daughter"], sheet, FakeAnki(answering=False), launch_anki=launcher, dictionary=cambridge())

    assert code == 0
    assert launcher.launches == 0
