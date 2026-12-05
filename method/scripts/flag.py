"""Compares every entry with every dictionary -> work/entries.pkl, work/sources.pkl."""
import collections, json, pickle, re
import phones as ph


def stems(w):
    """(stem, ending) pairs the spelling suggests."""
    if w.endswith("'s"):
        return [(w[:-2], 's')]
    if w.endswith("s'"):
        return [(w[:-1], '')]
    out = []
    for suf, kind in (('s', 's'), ('ed', 'd'), ('ing', 'ing'), ('ly', 'ly'), ('er', 'er'), ('est', 'est'), ('ness', 'ness'), ('less', 'less'), ('ful', 'ful'), ('able', 'able')):
        if w.endswith(suf) and len(w) - len(suf) >= 3 and not w.endswith('ss'):
            s = w[:-len(suf)]
            out.append((s, kind))
            if suf == 's' and s.endswith('ie'):
                out.append((s[:-2] + 'y', kind))
            if suf == 's' and s.endswith('e'):
                out.append((s[:-1], kind))
            if suf in ('ed', 'ing', 'er', 'est', 'able'):
                out.append((s + 'e', kind))
                if s[-1] == s[-2]:
                    out.append((s[:-1], kind))
            if s.endswith('i'):
                out.append((s[:-1] + 'y', kind))
    return out


def main():
    cmu = ph.load_cmu()
    src = ph.load_sources(cmu)
    freq = collections.Counter()
    for e in json.load(open(ph.R + '/sources/subtlex/index.json')):
        freq[e['word'].lower()] += e['count']
    words, names = set(), set()
    for line in open(ph.R + '/work/kaikki.tsv'):
        w, pos, *_ = line.split('\t')
        (names if pos == 'name' or w != w.lower() else words).add(w.lower())
    out = []
    for w, ps in cmu.items():
        root = re.sub("'s?$", '', w)
        is_word = root in words or any(s in words and s in cmu for s, _ in stems(root))
        if is_word and freq[w] >= 50:
            src[w].pop('sayhow', None)      # a person's name spelt like an everyday word
        for i, p in enumerate(ps):
            agree = {}
            for s, qs in src[w].items():
                agree[s] = (min(ph.distance(p, q) for q in qs), any(ph.same_stress(p, q) for q in qs))
            out.append(dict(word=w, i=i, p=p, agree=agree))
    pickle.dump(out, open(ph.R + '/work/entries.pkl', 'wb'))
    pickle.dump(src, open(ph.R + '/work/sources.pkl', 'wb'))
    print(len(cmu), 'words,', len(out), 'pronunciations')


if __name__ == '__main__':
    main()
