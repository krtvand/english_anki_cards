# Spec: Transcription of the Target english

Status: ready-for-agent

Vocabulary: `GLOSSARY.md` (in particular **Target phrase**, **Target english**, **Transcription**, **Proposal**, **Merge**, **Alternative**). Decision: `docs/adr/0003-transcription-in-comment.md`. The design discussion that produced this spec is in `.scratch/transcription/grilling.md`.

## Problem Statement

I learn English from Russian with Anki Notes made by the `/english-anki-cards` skill. A Note shows me the russian, then the english and a comment, but nothing tells me how the words I'm learning are actually pronounced. Today I have to open dictionary.cambridge.org myself, look up the US pronunciation of each word of the phrase, and copy the IPA into the comment by hand, or more often skip it. Pronunciation matters most for exactly the words I marked as the Target phrase, and I don't want IPA for the whole sentence cluttering the card when I only marked one or two words.

## Solution

Every Proposal the skill writes carries a Transcription of the Target english: the english words that translate the `*marked*` russian (or the whole english when the russian has no marks). It's written in the notation dictionary.cambridge.org uses for US English, as the first line(s) of the comment:

```
oldest daughter — /ˈoʊl.dɪst ˈdɑː.t̬ɚ/
```

The IPA comes from Cambridge itself: a new `anki-notes ipa` command looks the content words up and prints Cambridge's US pronunciation for each. The skill then assembles the Transcription from those words. It derives forms Cambridge has no entry for (`oldest` from `old`), and fills in function words (`my`, `is`) and contractions itself. Under the Proposal, never on the card, it tells me which words were derived, which Cambridge didn't have, and whether the lookup failed altogether, so I can spot-check before approving. A failed lookup never blocks the Row.

## User Stories

1. As a learner, I want each new Note's comment to start with the US Transcription of the Target english, so that I learn how the phrase I'm drilling sounds.
2. As a learner, I want only the Target english transcribed, not the whole sentence, so that the comment stays short and focused on what I marked.
3. As a learner, I want a Row with no `*marks*` to get a Transcription of the whole english sentence, so that a sentence I'm learning as a whole is pronounced as a whole.
4. As a learner, I want the Transcription in Cambridge's US notation (`ɑː`, `oʊ`, `ɚ`, `t̬`, syllable dots, `ˈ` stress), so that it matches what I see when I open the dictionary myself.
5. As a learner, I want the first US pronunciation from the Cambridge English Dictionary, not the Cambridge American Dictionary's `·`-style notation, so that every Transcription uses one consistent notation.
6. As a learner, I want each word in its dictionary (citation) form with its own stress, so that the Transcription is predictable and checkable word by word.
7. As a learner, I want a multi-word Target english in one pair of slashes, e.g. `heading out — /ˈhed.ɪŋ aʊt/`, so that it reads as one phrase.
8. As a learner, I want one `english — /ipa/` line per marked span, in sentence order, when the russian has several marked spans, so that each Target phrase has its own pronunciation.
9. As a learner, I want the Transcription lines to come first in the comment, before Alternatives and other notes, so that I always find them in the same place.
10. As a learner, I want the first variant when Cambridge lists several US pronunciations (`either`), so that the card shows one pronunciation, not a list.
11. As a learner, I want function words and contractions (`my`, `the`, `is`, `to`, `I'm`) included in the Transcription even though they are not looked up, so that the line covers the whole Target english.
12. As a learner, I want inflected forms (`oldest`, `heading`, `daughters`) derived from the lemma Cambridge gives, so that I get a Transcription even when Cambridge redirects to the base word.
13. As a learner, I want the Proposal to list the words whose IPA was derived rather than read off Cambridge (e.g. "derived: oldest (from old /oʊld/)"), so that I know which parts to spot-check.
14. As a learner, I want the Proposal to list words that Cambridge has no pronunciation for, so that I know those came from the model alone.
15. As a learner, I want the session to keep going when Cambridge can't be reached, with the Transcription written by the model and marked "unverified" in the Proposal, so that a network hiccup doesn't block my inbox.
16. As a learner, I want these flags only in the Proposal and never on the card, so that the Note's comment stays clean.
17. As a learner, I want the Transcription redone when I edit the english during the Proposal loop, so that it always matches the english I approve.
18. As a learner, I want each Note cut from one Row ("Several Notes") to carry its own Transcription for its own Target english, so that every card stands on its own.
19. As a learner, I want Alternatives in the comment to have no Transcription, so that the comment stays short.
20. As a learner, I want a Merge to append a Transcription only when the Merge replaces the Note's english, or when the Note's comment has no `/…/` line yet, so that existing Notes don't gain duplicate Transcriptions.
21. As a learner, I want the Transcription written back to the Sheet with the rest of the comment, so that the Sheet keeps reading as a log of what went to Anki.
22. As a learner, I want the existing Notes in Anki left untouched (no backfill), so that this change only affects new Proposals and Merges.
23. As the skill, I want one `ipa` call with all the content words of a Proposal, so that a lookup costs one command, not one per word.
24. As the skill, I want `ipa` to print one JSON line with, per word, the word asked, the headword Cambridge resolved it to and the list of US IPA strings, so that I can tell an exact entry (`went`) from a redirected lemma (`oldest` → `old`).
25. As the skill, I want a word with no entry, or an entry with no pronunciation (phrasal verbs, idioms), to come back with an empty IPA list rather than an error, so that one missing word doesn't spoil the others.
26. As the skill, I want a network failure, timeout or unexpected HTTP status to print `{"error": "..."}` and exit 1, like every other command, so that I handle it the same way.
27. As the skill, I want the IPA strings without the surrounding slashes and without HTML, so that I can join them directly.
28. As the maintainer, I want the Cambridge lookup behind a port with an in-memory fake, so that the `ipa` command is tested without the network, like `next` and `add`.
29. As the maintainer, I want the Cambridge HTML parsing tested against saved real pages, so that a change in Cambridge's layout shows up as a failing test with a clear cause.
30. As the maintainer, I want no new third-party dependency for the lookup, so that the tool stays as small as it is.

## Implementation Decisions

**The `ipa` command (CLI).**
- New subcommand `ipa` taking one or more words as positional arguments. It prints `{"words": [{"word", "headword", "us": [...]}, ...]}`, one entry per distinct word in the order given.
- `headword` is the headword of the entry Cambridge served (after any redirect), or empty when there is no entry. `us` is the list of the Cambridge English Dictionary's US IPA strings for that entry, first one first, without slashes or markup; empty when there is none.
- Failures follow the existing CLI contract: `{"error": "..."}` on stdout, exit 1. A word with no entry or no pronunciation is not a failure.
- `ipa` touches neither the Sheet nor Anki, so it must not start Anki or open the Sheet.

**Dictionary port.**
- A third port next to the Sheet and Anki ports, deliberately tiny: given one word, return the resolved headword and its US IPA list. The command layer gets an `ipa` function taking the port and the words and returning the JSON-ready dict, matching the other commands.
- An in-memory fake implements it for tests, alongside the existing fakes.

**Cambridge adapter.**
- Fetches `https://dictionary.cambridge.org/us/dictionary/english/<word>` with the standard library HTTP client (as the AnkiConnect adapter already does), a browser-like User-Agent, a timeout, and redirects followed. Checked on 2026-11-27: plain requests get a 200 with full HTML, no JS needed.
- Word → URL slug: lowercase, spaces to hyphens, URL-encoded.
- A redirect to the search/spellcheck page or a 404 means "no entry": empty headword and empty IPA, not an error.
- Parsing is a pure function from the HTML text to (headword, US IPA list), so it can be tested on saved pages:
  - Only the first dictionary block on the page (the Cambridge English Dictionary) counts. The Cambridge American Dictionary further down uses a different notation (`ˈdɔ·t̬ər`) and is ignored.
  - US IPA is the text of the `ipa` span inside a `us dpron-i` pronunciation block, with inner markup stripped (Cambridge wraps superscript/optional sounds in spans), deduplicated, in page order.
  - Headword is the first `hw dhw` span's text, markup stripped.
- No HTML-parsing dependency: the standard library parser or narrowly scoped regexes are enough.

**Skill (`english-anki-cards`) changes.**
- Add the `ipa` row to the CLI table, and a step between "Search" and "Proposal": work out the Target english for each Note, send its distinct content words (no function words, no contractions) to one `ipa` call, and assemble the Transcription.
- Add a **Transcription** rule block to "Writing a Proposal", covering user stories 1–12 and 17–22: format `english — /ipa/`, first lines of the comment, one line per marked span, citation forms, first variant, function words filled in by the model, inflections derived from the lemma in the same notation, no Transcription for Alternatives.
- The Proposal display gets an extra part listing derived words, words Cambridge didn't have, or "unverified" when `ipa` failed. It is never part of any field.
- The Merge rule: include a Transcription in `append_comment` only when the Merge replaces the Note's english or the Note's comment has no `/…/` line yet.
- Use the glossary terms (Target english, Transcription) in the skill text.

**No change** to the Note type, the Sheet columns, `add`, `update`, `find` or the comment-to-HTML conversion. The Transcription is plain text inside the comment (ADR 0003).

## Testing Decisions

- Good tests check external behaviour through the highest seam: the JSON a command returns for given port state, and the (headword, IPA) a parser returns for a given page. They don't check how the request is built or which regex matched.
- **Seam 1, the command layer:** test `ipa` with the in-memory dictionary fake. Cover several words in one call, order and de-duplication, a word with no entry (empty headword and IPA, not an error), and the fake raising the lookup failure (the command surfaces it as `CommandError`, and the CLI as `{"error"}`). Prior art: `tests/test_next.py`, `tests/test_find.py` with `tests/fakes.py`, and `tests/test_errors.py` for the error contract.
- **Seam 2, the Cambridge HTML parser:** test the pure parse function on real Cambridge pages saved as test fixtures, trimmed if large:
  - `daughter`: headword `daughter`, first US IPA `ˈdɑː.t̬ɚ`, and the American Dictionary's `ˈdɔ·t̬ər` is not included;
  - `old` (what `oldest` redirects to): headword `old`, IPA `oʊld`;
  - `went`: its own entry;
  - a phrasal-verb page with no pronunciation (e.g. `head out of something`): headword present, IPA empty;
  - the search/spellcheck page: no entry.

  Prior art: the pure-helper tests in `tests/test_adapters.py`.
- The live HTTP fetch and the skill's wording are verified by hand: run `uv run anki-notes ipa oldest daughter went` once against the real site, and run one session on Rows with marked, unmarked, multi-span and phrasal-verb Target phrases.

## Out of Scope

- Backfilling Transcriptions into Notes already in Anki or Rows already marked `1`.
- A separate Transcription field in the note type, a Sheet column, or card-template styling (rejected in ADR 0003).
- British pronunciation.
- Connected-speech forms (weak forms, flapping across word boundaries, linking).
- Transcribing Alternatives.
- Caching Cambridge lookups between sessions.
- Audio (Cambridge's mp3s) on the card.
- Any other dictionary as a source or fallback.

## Further Notes

- Cambridge's page layout is not an API and can change. The saved-page tests pin today's layout, and when the live site drifts, the skill still degrades to "unverified" rather than blocking.
- Scraping volume is tiny (a few words per Row, one user), but the adapter should still send one request per word and nothing more.
