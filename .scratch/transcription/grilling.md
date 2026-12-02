# Transcription for english-anki-cards: grilling

Goal: the `/english-anki-cards` skill adds a US transcription, in the form dictionary.cambridge.org uses, only for the marked part of the sentence.

Context: a Note has exactly three fields (`english`, `russian`, `comment`). The Target phrase is marked with `*asterisks*` in the **russian** sentence, but a transcription is of English text.

## Round 1

❓ **Q1** - **What exactly gets transcribed?** I take "the marked part" to mean *the part of the english sentence that translates the Target phrase*. For `Моей *старшей* дочке десять.` → `My oldest daughter is ten.`, that part is `oldest`. The glossary has no word for that part yet. Proposed term: **Target english**, "the words in the english sentence that render the Target phrase."

➡️ Yes. Transcribe only the Target english, and add **Target english** to the glossary.

ok
---

❓ **Q2** - **Row with no marks**: by the glossary, the whole sentence is then the Target phrase. Do we transcribe the whole english sentence (could be long, e.g. `I'm heading out, see you tomorrow`)?

➡️ Yes. Transcribe the whole sentence, since a Row without marks teaches the whole sentence. That keeps the rule consistent with the existing glossary.
ok
---

❓ **Q3** - **Where does it live on the card?**
- (a) The first line of the `comment`. No change to the Anki note type, the CLI or the Sheet columns. Only the skill changes.
- (b) A new `transcription` field in the `Sentences` note type plus a new Sheet column. It's cleaner for card styling, but it means changing the note type, the card template, the CLI and the Sheet, and the 667 older Notes would have the field empty.

➡️ (a). Put it as the first line of the comment, e.g. `oldest — /ˈoʊl.dɪst/`.
ok
---

❓ **Q4** - **Real lookup or Cambridge-style from memory?**
- (a) Actually fetch Cambridge's US pronunciation for each word.
- (b) Write IPA in Cambridge's US notation (`ɑː`, `oʊ`, `ɚ`, `t̬`, syllable dots) from the model's own knowledge.

Cambridge has entries for words and some idioms, not for arbitrary phrases. So for a multi-word Target english, (a) means looking up word by word and joining the results.

➡️ (a). Look each word up on Cambridge US and join them. When a word or form isn't found, fall back to (b) and flag that word in the Proposal so the user can check it.

I want you to find optimal way to find transcription
---

❓ **Q5** - **Existing Notes**: should we backfill transcriptions into Notes already in Anki?

➡️ No. Only new Proposals, and Merges (covered in the next round).

ok
## Answers (round 1)

- Q1: yes. **Target english** and **Transcription** are added to `GLOSSARY.md`.
- Q2: yes, an unmarked Row gets the whole sentence transcribed.
- Q3: (a), the first line of the comment.
- Q4: the user asked me to find the best method. Findings are below.
- Q5: no backfill.

## Q4 findings: how Cambridge behaves (checked 2026-11-27 with curl)

- Plain `curl` with a browser User-Agent gets the page (200), with no blocking and no JS needed.
- US IPA sits in `<span class="us dpron-i">…<span class="ipa dipa">`. Example: `daughter` → `ˈdɑː.t̬ɚ`.
- One page holds **two dictionaries with different notations**: the Cambridge English Dictionary gives `ˈdɑː.t̬ɚ`, and the Cambridge American Dictionary further down gives `ˈdɔ·t̬ər`. We must pick one.
- **Inflected forms have no IPA of their own.** `oldest` redirects to `old`, which only gives `oʊld`. `went` does have its own entry.
- **Phrasal verbs and phrases have no IPA.** `heading-out` redirects to `head out of something` with no pronunciation, and `see-you-later` and `take-it-easy` return pages with no IPA.
- There is never IPA for a whole phrase, so it always has to be put together from the individual words.

Conclusion: a pure lookup can't produce the Transcription. The best approach is a hybrid. A CLI command scrapes Cambridge US IPA for each word (lemmatised by Cambridge's redirect), and the model puts the Transcription together from those words, deriving inflections from the lemma (`oʊld` → `ˈoʊl.dɪst`). The Cambridge values keep the vowels and stress honest, and the model only adds endings and joins the words.

## Round 2

❓ **Q6** - **Who fetches Cambridge?**
- (a) A new CLI command, `uv run anki-notes ipa oldest daughter`, which prints `{"words": [{"word", "headword", "us": [...]}]}`. It's deterministic, takes one call, is testable with saved HTML, and the model never sees raw pages.
- (b) The model uses a web fetch per word. That's slower, goes through a summarising agent, and risks a made-up IPA.

➡️ (a).
ok

---

❓ **Q7** - **Which notation?** The Cambridge English Dictionary US (`ˈdɑː.t̬ɚ`: `ɑː`, `ɚ`, `t̬`, syllable dots) or the Cambridge American Dictionary (`ˈdɔ·t̬ər`)?

➡️ Cambridge English Dictionary US, the first `us` pronunciation on the page. It's what you see at the top of the page.
ok

---

❓ **Q8** - **Words Cambridge can't give directly** (inflections such as `oldest`, `heading`; words with no entry): the model derives them from the lemma's IPA in the same notation. Should the Proposal (not the card) list which words were derived, so you can spot-check them?

➡️ Yes. Show "derived: oldest (from old /oʊld/)" under the Proposal only.
ok

---

❓ **Q9** - **How a multi-word Transcription reads**: each word in its dictionary (citation) form with its own stress, in one pair of slashes, with no connected-speech reductions. Example: `heading out — /ˈhed.ɪŋ aʊt/`. When Cambridge gives several US variants (`either`), take the first.

➡️ Yes.
ok
---

❓ **Q10** - **Several marked spans** in one russian (`*старшей* дочке *десять*`): one Transcription line per span, in sentence order, each as `english — /ipa/`.

➡️ Yes.
ok
---

❓ **Q11** - **Alternatives**: do they get a Transcription too?

➡️ No, only the Target english of the main english sentence. It keeps the comment short.
ok
---

❓ **Q12** - **Merge**: when a Row is merged into an existing Note, does `append_comment` include a Transcription?

➡️ Yes, but only when the Merge replaces the Note's english, or the Note's comment has no `/…/` line yet.
ok
## Round 3 (last)

❓ **Q13** - **When Cambridge fails**: a word with no IPA or no entry comes back as `"us": []`. That is not an error, and the model derives the word itself and flags it as in Q8 ("not on Cambridge: …"). A network or HTTP failure prints `{"error": ...}` as usual, and the skill then writes the whole Transcription from its own knowledge, flags it in the Proposal as "unverified", and carries on rather than blocking the Row.

➡️ Yes.
ok
---

❓ **Q14** - **What gets looked up**: every distinct word of the Target english as typed, including function words (`my`, `is`) and contractions (`I'm`), all in one `ipa` call. When the user edits the english during the Proposal loop, the Transcription is redone.

➡️ exclude function words (`my`, `is`) and contractions (`I'm`)

---

❓ **Q15** - **ADR**: record "the Transcription lives in the comment, not in its own field; it comes from a Cambridge lookup per word that the model puts together" as `docs/adr/0003-transcription-in-comment.md`? A future reader would likely ask "why not a field?", and there was a real trade-off.

➡️ Yes.
ok
## Answers (rounds 2–3)

- Q6–Q13: accepted as recommended.
- Q14: function words and contractions are excluded from the lookup (see Q16).
- Q15: yes. Written as `docs/adr/0003-transcription-in-comment.md`.

## Round 4

❓ **Q16** - **Excluded words: left out of the lookup only, or out of the Transcription too?** For Target english `my oldest daughter`:
- (a) Only the lookup skips them, and the model writes them itself: `my oldest daughter — /maɪ ˈoʊl.dɪst ˈdɑː.t̬ɚ/`.
- (b) They're dropped from the Transcription: `oldest daughter — /ˈoʊl.dɪst ˈdɑː.t̬ɚ/`.

Whichever is chosen, "function word" means articles, pronouns and possessives, auxiliaries/`be`, prepositions and conjunctions.

➡️ (a). The line stays readable as a whole phrase, and function words are the ones the model gets right anyway.
ok
- Q16: (a). Function words are only skipped in the lookup; the Transcription covers the whole Target english.

## Shared understanding (to confirm)

1. **What**: the Transcription of the Target english (the english words that render the `*marked*` russian; the whole english when the russian has no marks). One `english — /ipa/` line per marked span, in sentence order, as the first lines of the comment. Alternatives get none. No backfill of existing Notes.
2. **Notation**: Cambridge English Dictionary US, the first `us` pronunciation on the page. Each word in its dictionary (citation) form with its own stress, one pair of slashes per span, first variant when there are several.
3. **Lookup**: a new `uv run anki-notes ipa <words…>` scrapes Cambridge and prints `{"words": [{"word", "headword", "us": [...]}]}`. A missing entry comes back as `"us": []`; a network or HTTP failure prints `{"error"}`. Only content words are sent; function words and contractions are not looked up but are still transcribed by the model.
4. **Assembly**: the model builds the line from the looked-up IPA, deriving inflections from the lemma. Below the Proposal (never on the card) it lists derived words, words not on Cambridge, or "unverified" when the lookup failed, and it never blocks the Row.
5. **Edits and Merge**: the Transcription is redone when the english is edited. A Merge appends one only when it replaces the Note's english or the Note's comment has no `/…/` line yet.
