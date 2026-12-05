"""Reads "Say How?" respellings into ARPAbet. load() -> [(name part, pronunciation)]."""
import difflib, os, re, sys, unicodedata
R = os.getcwd()
KEY = {'ā': 'EY', 'ä': 'AA', 'a': 'AE', 'â': 'EH', 'ē': 'IY', 'e': 'EH', 'ī': 'AY', 'i': 'IH', 'ō': 'OW', 'o': 'AA', 'ô': 'AO', 'oo': 'UW', 'ü': 'UH',
       'u': 'AH', 'û': 'AH', 'ə': 'AH', 'ch': 'CH', 'sh': 'SH', 'zh': 'ZH', 'th': 'TH', 'kh': 'K', 'oi': 'OY', 'ou': 'AW', 'ng': 'NG', 'ûr': 'ER', 'ər': 'ER', 'ck': 'K',
       'b': 'B', 'd': 'D', 'f': 'F', 'g': 'G', 'h': 'HH', 'j': 'JH', 'k': 'K', 'l': 'L', 'm': 'M', 'n': 'N', 'p': 'P', 'r': 'R', 's': 'S', 't': 'T', 'v': 'V',
       'w': 'W', 'y': 'Y', 'z': 'Z', 'c': 'K'}
VOWELS = {'AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'}


def syllable(s, only):
    stress = '1' if only or s == s.upper() and s != s.lower() else '0'
    s, out, i = s.lower(), [], 0
    if s == 'i':
        s = 'ē'
    while i < len(s):
        for n in (2, 1):
            p = KEY.get(s[i:i + n])
            if p and len(s[i:i + n]) == n:
                break
        else:
            return None
        out.append(p + stress if p in VOWELS else p)
        i += n
    return out if sum(p[-1].isdigit() for p in out) == 1 else None


def word(t):
    parts = [x for x in t.split('-') if x]
    out = []
    for s in parts:
        q = syllable(s, len(parts) == 1)
        if q is None:
            return None
        out += q
    if sum(p[-1] == '1' for p in out) > 1:      # a compound name: the last capitals are the main stress
        last = max(i for i, p in enumerate(out) if p[-1] == '1')
        out = [p[:-1] + '2' if p[-1] == '1' and i != last else p for i, p in enumerate(out)]
    return tuple(out) or None


def spell(w):
    return ''.join(c for c in unicodedata.normalize('NFD', w.lower().replace('’', "'")) if not unicodedata.combining(c))


def load():
    out, bad = [], 0
    for line in open(R + '/sources/sayhow/sayhow.txt'):
        m = re.match(r'([^(]+?)\s*(?:\([^()]*\)\s*)?\(([^()]+)\)\s*$', unicodedata.normalize('NFC', line.strip()))
        if not m:
            continue
        name, said = m[1], re.split(r'\s+', m[2].strip())
        last, _, first = name.partition(',')
        last, first = last.split(), [x for x in first.split() if x not in ('Dr.', 'Sir', 'Jr.')]
        parts = first + last
        # The guide often gives only the hard part of a name: pair each respelling with the part it looks like.
        like = lambda w, s: difflib.SequenceMatcher(None, spell(w), re.sub('[-əh]', '', spell(s))).ratio()
        if len(said) == len(parts):
            pairs = list(zip(parts, said))
        else:
            pairs = [(max(parts, key=lambda w: like(w, s)), s) for s in said]
        pairs = [(w, s) for w, s in pairs if like(w, s) >= .4]
        for w, t in pairs:
            p = word(t)
            if p:
                out.append((spell(w), p))
            else:
                bad += 1
    return out, bad


if __name__ == '__main__':
    got, bad = load()
    print(len(got), 'read', bad, 'unreadable')
    d = {}
    for w, p in got:
        d.setdefault(w, set()).add(' '.join(p))
    for w in sys.argv[1:]:
        print(w, d.get(w))
