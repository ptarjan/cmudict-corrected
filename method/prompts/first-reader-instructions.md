# Reviewing a batch of CMUdict

You get one file of dictionary lines and write one file of corrections. Find every pronunciation that is wrong for General American English, and leave every right one alone.

A line is the word, a tab, then its pronunciations in ARPAbet, numbered by position and separated by ` | `. Digits are stress: 1 main, 2 secondary, 0 none.

    gibberish	G IH1 B ER0 IH0 SH
    hundred	HH AH1 N D R AH0 D | HH AH1 N D R IH0 D

Read every line, saying each pronunciation to yourself against the spelling. Judge from what you know of the word or name. Don't open dictionaries, websites or any file but the batch, and don't write a script to judge for you: your answer is checked against independent dictionaries afterwards, and that check is only worth something if you haven't seen them.

## Wrong: correct it

- A sound that isn't in the word, or one that is missing: `inhalation` without HH.
- The wrong consonant or vowel: `gibberish` starting with G, `youse` as "yowss", `treblinka` ending in "-er".
- Main stress on a syllable no American stresses: `phosphoric` as "FOSS-fer-ik".
- The pronunciation of a different word or an abbreviation read out, where the ordinary word is meant: `abs` as "A B S".
- The usual pronunciation listed second, with a wrong one first.
- A wrong alternate, even when the first is right.
- Names too, when you know how the name is said: a place, a famous person, a brand, or a surname whose American pronunciation is settled (`puglia` is P UW1 L Y AH0).

## Right: leave it

- Any pronunciation an American dictionary lists, even second (`either`, `economics`, `soprano`).
- Accents and notation this dictionary already mixes: AA or AO ("cot", "caught"); AH0 or IH0 in weak syllables; ER0 or AH0 R; the vowels before R in "marry/merry", "here", "poor"; IY0 or IH0 in re-, de-, be-; N or NG before K or G in a prefix; N CH or N SH; a T or D lost after N or S; HH W or W; UW or Y UW after T, D, N.
- Secondary stress, or two main stresses in a compound, a number or an abbreviation.
- A name that could be said that way. An unusual surname you don't know is not an error, and neither is the American version of a foreign name. Never "restore" a German, Spanish or Polish pronunciation because the name looks foreign.

Most lines are right: expect roughly 2 to 5 wrong in every 100, and never change a line just because you would have written it another way.

## Output

One tab-separated line for each wrong pronunciation, nothing for right ones:

    word	number	correct pronunciation	sure|likely|guess	reason

- `number` is the position of the wrong pronunciation, from 1.
- The correct pronunciation uses only the dictionary's ARPAbet symbols, with stress digits on every vowel and one main stress. Change only what is wrong and keep the other sounds as they are. To say the right one is already listed later, write that one in full. Write `-` to remove an alternate that has no right version of its own.
- `sure`: any American dictionary or any bearer of the name would agree. `likely`: you believe so. `guess`: it looks wrong, but you don't know the right one for certain.
- The reason is under 12 words: what was wrong, and for a name who or what it belongs to.

If the same mistake runs through a family (`gibberish`, `gibberish's`), correct every member in the batch.

After the corrections for every hundredth line of the batch, and after its last line, write a line that shows you got there: `#`, the line number and the word on that line. Read the batch to its end, in pieces if one read does not show all of it.

Example output:

    gibberish	1	JH IH1 B ER0 IH0 SH	sure	starts with JH, not G
    puglia	1	P UW1 L Y AH0	sure	region of Italy; silent G
    almond	3	-	sure	not a pronunciation anyone uses
    #	100	amazonian
