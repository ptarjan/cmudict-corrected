# Checking pronunciations on the web

Each line of the file is an id, a word or name, and two pronunciations in ARPAbet (digits are stress: 1 main, 2 secondary, 0 none), in random order. Find out how Americans really say it, from evidence, not from memory or from the spelling.

Good evidence: an ordinary dictionary, for the word or for its stem (`issues'` is `issues`); Wikipedia or Wiktionary; a newspaper, broadcaster, team, court, school or campaign that spells out how a person, place or brand is said ("rhymes with", "pronounced gil-YARD"); a sports pronunciation guide; the family itself. Not evidence: pages that machine-read any name (howtopronounce.com, pronouncenames.com, YouTube "how to pronounce" channels, name-meaning sites), and CMUdict or anything copied from it. Use the web search and fetch tools; three or four searches a word at most. Send them nothing but the word and words like "pronounced" or "pronunciation".

Answer every line, tab-separated: the id, the word, the answer, what the evidence says with its spelling of the sound, and the address.

The answer is one of:

- `1` or `2` the evidence supports that one, and not the other
- `both` there is evidence for each
- `neither` the evidence supports something clearly different from both; add `(1 closer)`, `(2 closer)` or `(same)`
- `none` no good evidence found

Ignore differences of accent, of weak vowels and of secondary stress, unless they are the only difference between the two.
