"""Reads every source into ARPAbet, and measures how far apart two pronunciations are.

distance() is 0 for differences of notation or accent that CMUdict already
accepts, under 0.5 for weak-vowel detail, and 0.5 or more for a different sound.
"""
import functools, json, os, re
import sayhow
R = os.getcwd()          # the working folder: sources/, work/, batches/ and second/ go here
VOWELS = {'AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'}
PHONES = VOWELS | set('B CH D DH F G HH JH K L M N NG P R S SH T TH V W Y Z ZH'.split())

IPA = {
    'aɪ': 'AY', 'aj': 'AY', 'aʊ': 'AW', 'aw': 'AW', 'eɪ': 'EY', 'ej': 'EY', 'oʊ': 'OW', 'ow': 'OW', 'əʊ': 'OW', 'ɔɪ': 'OY', 'oɪ': 'OY',
    'ɔj': 'OY', 'æʊ': 'AW', 'ɜɹ': 'ER', 'ɝ': 'ER', 'ɚ': 'ER', 'əɹ': 'ER', 'ʌɹ': 'ER', 'ɜ': 'ER', 'ɑ': 'AA', 'ɒ': 'AA', 'a': 'AA', 'æ': 'AE',
    'ʌ': 'AH', 'ə': 'AH', 'ɐ': 'AH', 'ᵊ': 'AH', 'ɔ': 'AO', 'o': 'OW', 'ɛ': 'EH', 'e': 'EY', 'ɪ': 'IH', 'ᵻ': 'IH', 'ɨ': 'IH', 'i': 'IY', 'ʊ': 'UH', 'ɵ': 'UH',
    'u': 'UW', 'ʉ': 'UW', 'y': 'UW', 'ø': 'ER', 'œ': 'ER',
    'tʃ': 'CH', 'ʧ': 'CH', 'dʒ': 'JH', 'ʤ': 'JH', 'b': 'B', 'd': 'D', 'ð': 'DH', 'f': 'F', 'ɡ': 'G', 'g': 'G', 'h': 'HH', 'k': 'K', 'l': 'L', 'ɫ': 'L',
    'm': 'M', 'n': 'N', 'ŋ': 'NG', 'p': 'P', 'ɹ': 'R', 'r': 'R', 'ɻ': 'R', 's': 'S', 'ʃ': 'SH', 't': 'T', 'θ': 'TH', 'v': 'V', 'w': 'W', 'ʍ': 'W',
    'ʔ': 'T', 'j': 'Y', 'z': 'Z', 'ʒ': 'ZH', 'ɾ': 'DX', 'x': 'K', 'χ': 'K', 'ç': 'HH', 'ɬ': 'L', 'ɲ': 'N', 'ʎ': 'L',
}
MOBY = {'&': 'AE', '(@)': 'EH', 'A': 'AA', 'eI': 'EY', '@': 'AH', '-': 'AH', 'tS': 'CH', 'E': 'EH', 'i': 'IY', 'hw': 'W', 'I': 'IH', 'aI': 'AY',
        'dZ': 'JH', 'N': 'NG', 'O': 'AO', 'Oi': 'OY', 'OI': 'OY', 'AU': 'AW', 'oU': 'OW', 'u': 'UW', 'U': 'UH', '[@]': 'ER', 'S': 'SH', 'T': 'TH', 'D': 'DH',
        'j': 'Y', 'Z': 'ZH', 'R': 'R', 'x': 'K', 'Y': 'UW', 'y': 'UW', 'W': 'W', 'h': 'HH', 'ch': 'CH',
        **{c: c.upper() for c in 'bdfgklmnprstvwz'}}


def scan(text, table, longest=2):
    """Greedy read of a transcription. None if it has a symbol the table lacks."""
    out, stress, i = [], '0', 0
    while i < len(text):
        c = text[i]
        if c in "ˈ'":
            stress, i = '1', i + 1
            continue
        if c in 'ˌ,':
            stress, i = '2', i + 1
            continue
        if c in ' /.-ːˑ_':
            i += 1
            continue
        for n in range(longest, 0, -1):
            p = table.get(text[i:i + n])
            if p:
                break
        else:
            return None
        if p in VOWELS:
            p, stress = p + stress, '0'
        out.append(p)
        i += n
    if out and not any(p[-1] == '1' for p in out) and sum(p[-1].isdigit() for p in out) == 1:
        out = [p[:-1] + '1' if p[-1] == '0' else p for p in out]
    return tuple(out) or None


def from_ipa(ipa):
    """Every pronunciation one Wiktionary IPA string stands for: "(t)" is optional."""
    ipa = ipa.strip('/[]\\ ')
    ipa = re.sub('(.)[\u0329\u030d]', 'ᵊ\\1', ipa)  # the syllabic mark follows its consonant; a written ᵊ already precedes it
    ipa = re.sub('[\u035c\u0361\u032f\u0303ʰ\u02b2\u02e0\u032a\u0308\u0306\u031a]|⁽|⁾', '', ipa)
    ipa = ipa.replace('ɚɹ', 'əɹ').replace('ɝɹ', 'ɜɹ').replace('ɜːɹ', 'ɜɹ').replace('ɜr', 'ɜɹ').replace('ər', 'əɹ').replace('aːɹ', 'ɑɹ').replace('ɡ', 'ɡ')
    if '(' in ipa:
        forms = {re.sub(r'\(([^)]*)\)', r'\1', ipa), re.sub(r'\([^)]*\)', '', ipa)}
    else:
        forms = {ipa}
    return [p for p in (scan(f, IPA) for f in forms) if p]


def from_moby(text):
    out = []
    for m in re.finditer(r"/([^/]*)/|(Oi)|([',_ ])|(.)", text):
        tok = m[1] if m[1] is not None else m[2] or m[3] or m[4]
        if tok and tok not in '_ ':
            out.append(tok)
    phones, stress = [], '0'
    for t in out:
        if t in "',":
            stress = '1' if t == "'" else '2'
            continue
        p = MOBY.get(t)
        if not p:
            return None
        if p in VOWELS:
            p, stress = p + stress, '0'
        phones.append(p)
    if sum(p[-1].isdigit() for p in phones) == 1:
        phones = [p[:-1] + '1' if p[-1].isdigit() else p for p in phones]
    return tuple(phones) or None


def base(p):
    return p.rstrip('012')


@functools.lru_cache(maxsize=1 << 18)
def canon(phones):
    """Folds notation: ER is vowel + R, HH W is W, N before a velar is NG, "nch" is "nsh"."""
    out = []
    for i, p in enumerate(phones):
        b, nxt = base(p), phones[i + 1] if i + 1 < len(phones) else ''
        if b == 'ER':
            out.append('ER' + p[2:])
            if nxt != 'R':
                out.append('R')
        elif b == 'AH' and nxt == 'R':
            out.append('ER' + p[2:])
        elif b == 'HH' and nxt == 'W':
            continue
        elif b == 'N' and nxt in ('K', 'G'):
            out.append('NG')
        elif b == 'CH' and out and out[-1] == 'N':
            out.append('SH')
        elif out and out[-1] == p and p[-1] not in '012':
            continue
        else:
            out.append(p)
    return tuple(out)


WEAK = {'AH', 'IH', 'EH', 'UH', 'ER'}
REDUCIBLE = {'AA', 'AE', 'AO', 'OW', 'EY', 'UW', 'AY', 'IY'} | WEAK
FRONT_R, HIGH_R, BACK_R = {'EH', 'EY', 'AE'}, {'IH', 'IY'}, {'UH', 'AO', 'UW', 'ER', 'OW'}
SOFT = [{'S', 'Z'}, {'TH', 'DH'}, {'ZH', 'JH'}, {'T', 'DX'}, {'D', 'DX'}]


def sub_cost(a, b, before_r, r_then_vowel):
    if a == b:
        return 0
    x, y = base(a), base(b)
    if (x in VOWELS) != (y in VOWELS):
        return 0.3 if {x, y} == {'Y', 'IY'} or {x, y} == {'W', 'UW'} else 2
    if x not in VOWELS:
        if 'DX' in (x, y) and {x, y} <= {'T', 'D', 'DX'}:
            return 0
        return 0.5 if {x, y} in SOFT else 1
    if x == y:
        return 0
    if {x, y} == {'AA', 'AO'}:
        return (0.2 if r_then_vowel else 1) if before_r else 0
    if before_r and any({x, y} <= s for s in (FRONT_R, HIGH_R, BACK_R, WEAK - {'ER'} if a[-1] == '0' else {'ER', 'AH'})):
        return 0
    a0, b0 = a[-1] != '1', b[-1] != '1'
    if a0 or b0:
        if {x, y} <= WEAK or {x, y} == {'IY', 'IH'}:
            return 0 if a0 and b0 else 0.4
        if a0 and b0 and {x, y} <= REDUCIBLE and (x in WEAK or y in WEAK):
            return 0.3
        return 0.6
    return 1


def gap_cost(p, prev, nxt):
    b = base(p)
    if b == 'AH' and p[-1] == '0':
        return 0.3
    if b == 'ER' and p[-1] == '0':
        return 0.3
    if b == 'Y' and nxt and base(nxt) in ('UW', 'UH', 'ER', 'AH'):
        return 0.1 if prev in ('T', 'D', 'N', 'S', 'Z', 'L', 'TH', 'SH', 'CH', 'JH') else 0.6
    if b in ('T', 'D') and prev in ('N', 'S', 'K', 'P') or b == 'P' and prev == 'M' or b == 'K' and prev == 'NG':
        return 0.4
    if b == 'G' and prev == 'NG':
        return 0.5
    return 1.5 if b in VOWELS else 1


@functools.lru_cache(maxsize=1 << 19)
def distance(a, b):
    """Segments only; stress() compares the main stress."""
    a, b = canon(a), canon(b)
    if a == b:
        return 0.0
    n, m = len(a), len(b)
    get = lambda s, i: s[i] if 0 <= i < len(s) else ''
    gap_b = [gap_cost(b[j], get(b, j - 1), get(b, j + 1)) for j in range(m)]
    row = [0.0]
    for g in gap_b:
        row.append(row[-1] + g)
    for i in range(n):
        ga = gap_cost(a[i], get(a, i - 1), get(a, i + 1))
        before_r = get(a, i + 1) == 'R'
        r_then_vowel = before_r and base(get(a, i + 2)) in VOWELS
        new = [row[0] + ga]
        for j in range(m):
            new.append(min(row[j] + sub_cost(a[i], b[j], before_r and get(b, j + 1) == 'R', r_then_vowel), row[j + 1] + ga, new[j] + gap_b[j]))
        row = new
    return round(row[-1], 2)


def same_stress(a, b):
    """False when both mark one main stress, on different syllables."""
    va, vb = [[p[-1] for p in s if p[-1].isdigit()] for s in (a, b)]
    if len(va) != len(vb) or va.count('1') != 1 or vb.count('1') != 1:
        return True
    return va.index('1') == vb.index('1')


def load_cmu(path=R + '/sources/cmu-corrected/cmudict.dict'):
    out = {}
    for line in open(path):
        head, *p = line.split(' #')[0].split()
        out.setdefault(re.sub(r'\(\d+\)$', '', head), []).append(tuple(p))
    return out


def load_sources(words):
    """word -> {source: [pronunciations]}."""
    out = {w: {} for w in words}

    def add(w, src, p):
        w = w.lower()
        if p and w in out and p not in out[w].setdefault(src, []):
            out[w][src].append(p)
    for name in ('gold', 'silver'):
        for w, v in json.load(open(f'{R}/sources/misaki/us_{name}.json')).items():
            for s in (v.values() if isinstance(v, dict) else [v]):
                for p in from_ipa(s.replace('A', 'eɪ').replace('I', 'aɪ').replace('W', 'aʊ').replace('Y', 'ɔɪ').replace('O', 'oʊ')) if s else []:
                    add(w, name, p)
    for line in re.split(r'[\r\n]+', open(R + '/sources/moby/mpron.txt', encoding='latin-1').read()):
        if ' ' in line:
            w, t = line.split(' ', 1)
            add(w.split('/')[0].replace('_', ' '), 'moby', from_moby(t))
    for line in open(R + '/work/kaikki.tsv'):
        w, pos, tags, ipa = line.rstrip('\n').split('\t')
        if not ipa:
            continue
        t = set(tags.split(','))
        us = t & {'US', 'General-American', 'GA', 'GenAm', 'Canada', 'North-America', 'North-American'}
        if us or tags == '' or not t & {'UK', 'Received-Pronunciation', 'RP', 'Australia', 'General-Australian', 'New-Zealand', 'Scotland', 'Ireland', 'India', 'South-Africa', 'obsolete', 'archaic', 'Southern-England', 'British', 'Wales', 'Northern-England', 'dialectal', 'Southern-US', 'African-American-Vernacular-English', 'Indian-English', 'Middle-English', 'Jamaica', 'Singapore', 'Hong-Kong'}:
            src = 'wikt'
        else:
            src = 'wiktuk'
        for p in from_ipa(ipa):
            add(w, src, p)
    for w, p in sayhow.load()[0]:
        add(w, 'sayhow', p)
    return out
