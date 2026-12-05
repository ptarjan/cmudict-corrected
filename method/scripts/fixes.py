"""Reads reviewers' fixes and second readers' answers. Used by merge.py."""
import collections, glob, hashlib, os
import phones as ph, tiers
ANSWERS = ('1', '2', 'mostly1', 'mostly2', 'both', 'unsure')


def mains(p):
    return sum(x[-1] == '1' for x in p)


def legal(p, old=()):
    """None if p is well-formed, else what is wrong with it. Letters read out may keep several main stresses."""
    for x in p:
        b = x.rstrip('012')
        if b not in ph.PHONES or len(x) - len(b) != (b in ph.VOWELS):
            return f'illegal symbol {x}'
    return None if 1 <= mains(p) <= max(1, mains(old)) else 'needs exactly one main stress'


def same(a, b):
    return ph.distance(a, b) < .4 and ph.same_stress(a, b)


def listed(src, w, p):
    return [s for s in tiers.US if any(same(p, q) for q in src.get(w, {}).get(s, []))]


def support(src, w, old, new):
    """(sources that list the old one, sources that list the new one). The match is loose, so a source
    that is near both only counts for the nearer."""
    def near(p, s):
        return min(ph.distance(p, q) for q in src[w][s]) + .2 * (mains(p) != 1)
    o, n = listed(src, w, old), listed(src, w, new)
    return [s for s in o if s not in n or near(old, s) <= near(new, s)], [s for s in n if s not in o or near(new, s) <= near(old, s)]


def read_batch(fin, fout, marks):
    """(words, fixes, problems). A batch whose progress lines are missing is unfinished: fixes is None."""
    words = collections.OrderedDict()
    for line in open(fin):
        w, ps = line.rstrip('\n').split('\t')
        words[w] = [tuple(p.split()) for p in ps.split(' | ')]
    if not os.path.exists(fout):
        return words, None, ['no answer yet']
    order, seen, fixes, bad = list(words), {}, [], []
    for line in open(fout):
        c = [x.strip() for x in line.rstrip('\n').split('\t')]
        if c == ['']:
            continue
        if c[0] == '#':
            if len(c) >= 3 and c[1].isdigit():
                seen[int(c[1])] = c[2]
            continue
        why = None
        if len(c) < 4:
            why = 'too few columns'
        elif c[0] not in words:
            why = 'word not in batch'
        elif not c[1].isdigit() or not 1 <= int(c[1]) <= len(words[c[0]]):
            why = 'no such position'
        elif c[3] not in ('sure', 'likely', 'guess'):
            why = 'no confidence given'
        elif c[2] == '-':
            why = None if len(words[c[0]]) > 1 else 'would remove the only pronunciation'
        else:
            why = legal(c[2].split(), words[c[0]][int(c[1]) - 1])
        if not why and any((c[0], int(c[1])) == f[:2] for f in fixes):
            why = 'second fix for one position'
        if why:
            bad.append(f'{why}: {line.strip()}')
        else:
            fixes.append((c[0], int(c[1]), c[2], c[3], c[4] if len(c) > 4 else ''))
    want = {n: order[n - 1] for n in [*range(100, len(order), 100), len(order)]}
    missing = [n for n, w in want.items() if seen.get(n) != w]
    if marks and missing:
        return words, None, [f'unfinished: progress lines missing or wrong at {missing}']
    return words, fixes, bad


def write(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.part', 'w') as f:
        f.writelines('\t'.join(map(str, r)) + '\n' for r in rows)
    os.replace(path + '.part', path)


def proposals(words, fixes, src):
    """One dict per fix. `new` is what should be said instead of `old`; for an alternate that is to be
    removed it is the word's first pronunciation, as corrected."""
    text = {(w, i): tuple(t.split()) for w, i, t, *_ in fixes if t != '-'}
    for w, i, t, conf, why in fixes:
        ps, other = words[w], 1 if i > 1 else 2
        old = ps[i - 1]
        new = text.get((w, i)) or text.get((w, other)) or ps[other - 1]
        kind = 'remove' if t == '-' else 'move' if new in ps and new != old else 'replace'
        if new == old or kind == 'replace' and ph.distance(new, old) == 0 and same(new, old) and mains(old) == 1:
            kind = 'notation'
        k = hashlib.sha1(f"{w}/{i}/{' '.join(old)}/{' '.join(new)}".encode()).hexdigest()[:8]
        has_old, has_new = support(src, w, old, new)
        yield dict(word=w, i=i, old=old, new=new, conf=conf, why=why, kind=kind, key=k, flip=int(k, 16) % 2,
                   has_old=has_old, has_new=has_new)


def question(f):
    """The blind choice: both pronunciations, in an order that is random but the same on every run."""
    x, y = (f['new'], f['old']) if f['flip'] else (f['old'], f['new'])
    return f['key'], f['word'], ' '.join(x), ' '.join(y)


def verdict(f, ans):
    """A reader's answer in terms of the fix: new, old, mostly-new, mostly-old, both, unsure or None."""
    if ans is None or ans in ('both', 'unsure'):
        return ans
    return ('mostly-' if ans.startswith('mostly') else '') + ('new' if (ans[-1] == '1') == bool(f['flip']) else 'old')


def read_answers(pattern):
    out = {}
    for f in sorted(glob.glob(pattern)):
        for line in open(f):
            c = line.split()
            if len(c) == 2 and c[1] in ANSWERS:
                out[c[0]] = c[1]
    return out
