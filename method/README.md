# How the fixes are made

There are three kinds of fix: [rules](#1-rules) that change many words the same way, [words fixed by hand](#2-words-fixed-by-hand), and [words fixed by AI readers](#3-words-fixed-by-ai-readers). Each is explained below, then [how accurate the AI fixes are](#how-accurate-the-ai-fixes-are), their [limits](#known-limits), and the [files](#files).

Pronunciations are in [ARPAbet](https://en.wikipedia.org/wiki/ARPABET). "Old" is a pronunciation before a fix and "new" is the one proposed instead.

The order matters. The rules and hand fixes came first, and the AI readers read the result, so they could change those words too. A word with a hand or AI fix gets exactly the pronunciations listed for it, and the rules don't run on it again.

## 1. Rules

Five rules, applied in this order. The code is [`export-cmudict.ts`](https://github.com/ptarjan/ingglish/blob/main/packages/dictionary/scripts/export-cmudict.ts), which says which words each rule applies to, and [`normalize-pronunciations.ts`](https://github.com/ptarjan/ingglish/blob/main/packages/dictionary/scripts/normalize-pronunciations.ts), which makes the changes.

Spelling says little about how a name is said, so some rules apply only to words in use: those in [SUBTLEX-US](https://www.npmjs.com/package/subtlex-word-frequencies), a word list from American film and TV subtitles. A possessive or hyphenated word counts as the word it ends in.

| Rule | What it does | Exceptions |
| --- | --- | --- |
| `weekday` | Days of the week, their plurals and possessives end in "day", not "dee". | Only the first pronunciation changes. |
| `n before k or g` | N before K or G becomes NG (`pancreas`). If no vowel, L, R, W or Y follows the G, the G goes too. | Not where a prefix or a compound meets the rest of the word, as in `include` and `pancake`, where dictionaries keep N. |
| `weak ending` | The weak vowel is IH0 in -ed, -es, -'s, -est, -ist, -ge (as in -age), -ice, -it, -et and -ical, and AH0 in -ity, -ness and -less. Only AH0 and IH0 change. | Not `-aed` (`subpoenaed`), nor S after A or U (`pizzas`). For -ed, -et, -it, -ge and -ice, only words in use, because names end in those by accident (`ahmed`). |
| `cot or caught` | AA becomes AO where the spelling shows the vowel of "caught": au, aw, ough, alk, all. In words like `coffee`, `boss` and `dog`, it does so only if CMUdict lists that pronunciation too. AO becomes AA in words starting with a plain O, like `online`. | Only words in use, and only the first pronunciation. Not before R. |
| `re- prefix` | `R AH0` at the start of a word spelled re- becomes `R IH0`, before a consonant. | Only words in use. `R IY0` stays. |

If the corrected pronunciation was already listed as an alternate, it trades places with the first one, so nothing is lost or listed twice.

The rules skip these words, which they would make worse: `avant-garde`, `clogging`, `gawain`, `grandkid`, `grandkids`, `hundred`, `jogging`, `kebab-n-kurry`, `nomenclature`, `ot`, `renault`, `rene`, `renee`, `vancouver`, `vancouver's`.

## 2. Words fixed by hand

75 words, in [`hand.tsv`](hand.tsv) with the reason for each. The AI readers later changed seven of them further. Words corrected by hand after the readings are in [`later.tsv`](later.tsv), which overrides everything else.

## 3. Words fixed by AI readers

| | Read-through | Second look |
| --- | ---: | ---: |
| Words read | 126,052 | 4,454 |
| Fixes accepted | 5,492 | 365 |
| Words changed by them | 5,346 | 363 |
| Fixes not accepted | 3,268 | 124 |

One of the 5,346, `fine`, was then put back by hand: the fix would have removed the pronunciation of the Irish party Fine Gael, which CMUdict lists on purpose. So 5,345 are published.

### Step 1: a first reader proposes fixes

The dictionary was split into 105 batches of about 1,200 words. For each batch, a fresh session of Claude Opus, at medium effort, read every line and wrote down each wrong pronunciation, the right one, how sure it was (sure, likely or guess) and a short reason.

It worked from its own knowledge and was told to open no dictionary or website. It was also told to leave alone differences of accent and notation, anything an American dictionary lists, and names it doesn't know. After every hundred lines it had to copy out the word it had reached. A batch without those marks was read again.

A script dropped badly formed answers and fixes that only changed notation.

Instructions: [prompt](prompts/first-reader.md), [details](prompts/first-reader-instructions.md).

### Step 2: a second reader compares, blind

Each proposed fix became a question: the word and two pronunciations, old and new, in random order. Claude Fable, at medium effort, answered one of:

- only this one is right
- both are heard, but this one is usual
- either is normal
- unsure

It wasn't told which was old. A different model was used so that the two would be less likely to share a mistake.

About one question in ten was a **decoy**: a word whose old pronunciation is in a dictionary, against a clearly different one from another dictionary. Answering "only the new one is right" there is a mistake, so decoys show how easily the reader is fooled.

Instructions: [prompt](prompts/second-reader.md), [details](prompts/second-reader-instructions.md).

### Step 3: a fixed rule decides

No AI takes part in this step. The rule uses the second reader's answer and four other dictionaries:

| Second reader | Other dictionaries | Result |
| --- | --- | --- |
| Only the new one is right | None has the old one | **Replace** the old one. If the first reader was guessing, a dictionary must also have the new one. |
| Only the new one is right, or it is usual | More have the new one than the old one | **Put the new one first** and keep the old one after it. Only for a word's first pronunciation. |
| Anything else | | No change |

The first row that fits applies. "None has the old one" includes words that no dictionary has at all. About half of the AI fixes (2,961 words) rest on the two readers alone, with no dictionary that has the new pronunciation. `changes.tsv` shows which.

A fix can also remove an alternate. It is then compared with the pronunciation that would be kept, and goes only if that one is really in the final entry.

The rule is `rule()` in [`merge.py`](scripts/merge.py).

The dictionaries:

| Dictionary | Licence |
| --- | --- |
| [Misaki](https://github.com/hexgrad/misaki), American word lists | Apache 2.0. It doesn't say where its pronunciations come from. |
| [Moby Pronunciator](https://www.gutenberg.org/ebooks/3205) | Public domain |
| [Wiktionary](https://kaikki.org/dictionary/English/), without the pronunciations marked as British or another non-American accent | CC BY-SA |
| [Say How?](https://www.loc.gov/nls/who-we-are/guidelines-and-specifications/say-how/), the Library of Congress guide to names. Not used for common words. | US government work |

A dictionary "has" a pronunciation if it lists one with the same main stress and nearly the same sounds, ignoring accent and weak vowels. [`phones.py`](scripts/phones.py) measures this. If a listed pronunciation is close to both old and new, it counts for the nearer.

The dictionaries only answer yes or no. Every new pronunciation was written by the first reader, so none of their text is copied here.

### Step 4: a second look

The first reader misses some mistakes, mostly in words where the other dictionaries disagree with CMUdict. So 4,454 words were read again: those it had proposed no fix for, with a pronunciation that none of the dictionaries with that word has.

Claude Opus was told only that other dictionaries disagree, not what they say. Its fixes then went through steps 2 and 3 unchanged. Most accepted fixes (264 of 365) put a new pronunciation first and keep the old one.

Instructions: [prompt](prompts/second-look.md), used with the first reader's details.

### Step 5: a review of fixes turned down

The rule turns a fix down if a single other dictionary has the old pronunciation, or if the second reader thinks both are heard. That left mistakes in ordinary words: `triage` was still "TRY-ij".

So one session of Claude Opus went through 509 of the fixes turned down, for 498 words: those that seemed to be ordinary words, though many turned out to be names. It could look words up, but decided most from its own knowledge. It put first what most Americans say, kept the old pronunciation after it if people say it, removed an alternate only if nobody does, and left doubtful words alone. In some cases it corrected the proposed fix.

It changed 408 of the 498 words, and 6 related ones, such as `outperforms` to match `outperformed`. All 414 are in [`review.tsv`](review.tsv) with the reason for each. Nothing else confirmed these decisions, and their accuracy was not measured.

## How accurate the AI fixes are

**Are the replacements right?** This was measured on the first four batches, a random 4,852 words. It covers the fixes where the first reader was not guessing and the second said only the new one is right. They were judged by evidence neither reader had seen: the four dictionaries where they have the word, with the dictionary part of the rule switched off, and otherwise a web search for a random sample ([instructions](prompts/web-check.md)). The search was also done by an AI that wasn't told which pronunciation was old. There was evidence for 148 fixes:

| Result | Fixes | Share | 95% bounds |
| --- | ---: | ---: | --- |
| Right | 130 | 88% | 82% to 93% |
| Right, or closer than before | 140 | 95% | 90% to 98% |
| Worse than before | 0 | 0% | 0% to 2.5% |

Of the 8 not in the table, 4 have dictionaries listing both pronunciations and 4 match neither.

**Is the second reader fooled?** In the read-through it wrongly chose "only the new one" on 3 of 1,057 decoys (0.3%), and in the second look on 1 of 56.

**How many mistakes are found?** Before any reader saw them, 60 words in a separate sample of 1,260 were marked as clearly wrong, with the dictionaries in view. 51 of them (85%, 95% bounds 73% to 93%) are changed in this copy.

## Known limits

- The accuracy figures are for replacements in the read-through. Fixes that put a new pronunciation first, the second look (beyond its decoys), the review, the rules and the hand fixes were not measured.
- Of the 63 fixes looked up on the web, 19 had no good evidence, mostly rare surnames, and are left out of the figures. Some of the evidence was only for a related name or its language of origin. Related names, such as `angelini` and `angeloni`, count separately. So the true bounds are somewhat wider.
- "Right" means the main sounds and stress match. Weak vowels and secondary stress are not judged.
- The AI models learned from text that may include these dictionaries and CMUdict itself, so agreement is not fully independent.
- A name can be said in several ways. A fix often follows its best-known bearer.
- AI readers don't give the same answers twice, so a new run would find somewhat different fixes.

## Files

### `changes.tsv`

[`changes.tsv`](../changes.tsv) has one row for every word that differs from CMUdict:

| Column | What it is |
| --- | --- |
| `word` | The word |
| `upstream` | Every pronunciation CMUdict lists, in order, separated by `\|` |
| `corrected` | Every pronunciation listed here |
| `reason` | What found the mistake: the rules by name, `hand`, `read-through`, `second look` or `review` |
| `note` | What was wrong: the rule, or the reason given for this word |
| `confirmed by` | What supports the fix: `rule`, `hand`, `review`, or `second reader` and any dictionaries that have the new pronunciation |

Where a word has several reasons, they are in order, rules first.

### `not-accepted.tsv`

[`not-accepted.tsv`](not-accepted.tsv) has the 2,991 proposed fixes that were not used, even after the review: 2,977 the rule turned down, 7 badly formed ones, 6 removals that depended on another fix that was turned down, and `fine`. Many are probably right, but not certain enough.

| Column | What it is |
| --- | --- |
| `word` | The word |
| `old` | The pronunciation as the reader saw it, after the rules and hand fixes |
| `proposed` | The one proposed instead, or `-` to remove it |
| `first reader was` | `sure`, `likely` or `guess` |
| `why not` | Why it was not accepted |
| `first reader said` | The first reader's reason |
| `found by` | `read-through` or `second look` |

### `prompts/`

The AI instructions, word for word, except that file locations are shortened and the line choosing the model is left out.

### `scripts/`

The scripts behind section 3, for Python 3. File locations are changed, code that no step needs is removed, and the downloads are joined into one script. The readers' raw answers and the downloaded dictionaries are not included. With those, these scripts give exactly the published list of corrections.

Run them from an empty folder, in this order:

1. `download.py` fetches the dictionaries, about 550 MB.
2. `extract_wiktionary.py`, then `flag.py`, compare every word with them. They use `phones.py`, `sayhow.py` and `tiers.py`.
3. `make_batches.py` writes the batches. Have the first reader answer them.
4. `merge.py choices` writes the second reader's questions, using `fixes.py`. Have it answer them.
5. `merge.py` applies the rule.
6. `second_look.py write` writes the batches of the second look. Repeat steps 4 and 5 with `--dir second`.
7. `compile.py hand.tsv review.tsv later.tsv corrections.tsv` joins everything into [the list of corrections](https://github.com/ptarjan/ingglish/blob/main/packages/dictionary/scripts/corrections.tsv), which `export-cmudict.ts` applies to CMUdict.
