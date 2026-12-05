"""Checks reviewers' answers, applies the acceptance rule, writes the results.

    merge.py           check every answer and write result/*.tsv
    merge.py choices   also write choices/in/*.tsv: the fixes the second reader hasn't been asked about
    --dir second       work on another folder laid out like batches/ (in/ and out/)

Everything is recomputed from in/, out/ and choices/ on each run, so it is safe to rerun at any
time. Existing choice files are never rewritten, only added to.

The rule is rule() below. Results: entries.tsv (word, old pronunciations, new ones), corrections.tsv
(each accepted fix with its ground), unverified.tsv (fixes not accepted, and why), problems.tsv.
"""
import argparse, collections, glob, hashlib, os, pickle
import phones as ph
from fixes import listed, mains, proposals, question, read_answers, read_batch, same, verdict, write
import tiers
PER_CHOICE, PER_DECOY = 300, 10          # every tenth line of a choice file is a decoy
PUBLISHER = {s: 'misaki' if s in ('gold', 'silver') else s for s in tiers.US}


def rule(f, said):
    """(what to do, why) for one fix, given the second reader's verdict.

    replace  the new pronunciation takes the place of the old one
    first    the new one goes first and the old one is kept after it
    None     nothing changes
    """
    old, new = ({PUBLISHER[s] for s in f[k]} for k in ('has_old', 'has_new'))
    if said is None:
        return None, 'second reader not asked yet'
    if said not in ('new', 'mostly-new'):
        return None, 'second reader: ' + said
    if said == 'new' and not old and (new or f['conf'] != 'guess'):
        return 'replace', 'second reader' + (' and dictionary: ' + ','.join(sorted(new)) if new else '')
    if f['i'] == 1 and len(new) > len(old) and f['kind'] != 'remove':
        return 'first', 'second reader and dictionary: ' + ','.join(sorted(new))
    if old:
        return None, 'a dictionary lists the present one: ' + ','.join(sorted(old))
    return None, 'first reader guessed' if said == 'new' else 'second reader: both are heard'


def apply(ps, accepted):
    """The word's pronunciations after its accepted fixes [(fix, what to do)], without repeats."""
    out = {i: [p] for i, p in enumerate(ps, 1)}
    final = {f['i']: f['new'] for f, _ in accepted}
    for f, do in accepted:
        # An alternate goes only if what replaces it is really in the entry.
        if f['kind'] == 'remove' and f['new'] in [final.get(i, p) for i, p in enumerate(ps, 1) if i != f['i']]:
            out[f['i']] = []
        elif f['kind'] != 'remove':
            out[f['i']] = [f['new']] + ([f['old']] if do == 'first' else [])
    return list(dict.fromkeys(p for i in sorted(out) for p in out[i]))


def decoys(src, taken):
    """Endless fixes that must be refused: a US source lists the dictionary's pronunciation, and one lists a
    clearly different one. The same on every run, in an order that looks random."""
    words = {w: ps for w, ps in ph.load_cmu().items() if len(ps) == 1 and w not in taken}
    for w in sorted(words, key=lambda w: hashlib.sha1(w.encode()).hexdigest()):
        ps = words[w]
        if listed(src, w, ps[0]):
            alt = [q for s in tiers.US for q in src[w].get(s, []) if not same(q, ps[0]) and mains(q) == 1
                   and all(x.rstrip('012') in ph.PHONES for x in q) and .6 <= ph.distance(q, ps[0]) < 3]
            if alt:
                yield from proposals({w: ps}, [(w, 1, ' '.join(alt[0]), 'sure', 'decoy')], src)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what', nargs='?', choices=['choices'])
    ap.add_argument('--dir', default=ph.R + '/batches')
    ap.add_argument('--no-marks', action='store_true', help='accept answers written before progress lines existed')
    a = ap.parse_args()
    src = pickle.load(open(ph.R + '/work/sources.pkl', 'rb'))
    answers = read_answers(a.dir + '/choices/out/*.tsv')
    asked = {line.split('\t')[0] for f in glob.glob(a.dir + '/choices/in/*.tsv') for line in open(f)}
    accepted, entries, unverified, problems, ask, state = [], [], [], [], [], collections.Counter()
    for fin in sorted(glob.glob(a.dir + '/in/*.tsv')):
        n = os.path.basename(fin)[:-4]
        words, fixes, bad = read_batch(fin, f'{a.dir}/out/{n}.tsv', not a.no_marks)
        problems += [(n, b) for b in bad]
        if fixes is None:
            state['words waiting for an answer'] += len(words)
            continue
        done = collections.defaultdict(list)
        for f in proposals(words, fixes, src):
            if f['kind'] == 'notation':
                state['fixes that only change notation, dropped'] += 1
                continue
            do, why = rule(f, verdict(f, answers.get(f['key'])))
            row = (f['word'], f['i'], ' '.join(f['old']), '-' if f['kind'] == 'remove' else ' '.join(f['new']), f['conf'])
            if do:
                done[f['word']].append((f, do))
                accepted.append((*row, do, why, f['why']))
            else:
                unverified.append((*row, why, f['why']))
                if f['key'] not in asked:
                    ask.append(f)
        state['words read, left alone'] += len(words) - len({f[0] for f in fixes})
        for w, fs in done.items():
            new = apply(words[w], fs)
            if new == words[w]:
                state['words whose alternate stays, as the fix it relies on was not accepted'] += 1
            else:
                entries.append((w, *(' | '.join(' '.join(p) for p in ps) for ps in (words[w], new))))
    for name, rows in (('entries', entries), ('corrections', accepted), ('unverified', unverified)):
        write(f'{a.dir}/result/{name}.tsv', sorted(rows))
    write(a.dir + '/result/problems.tsv', problems)
    if a.what == 'choices' and ask:
        os.makedirs(a.dir + '/choices/out', exist_ok=True)
        first = len(glob.glob(a.dir + '/choices/in/*.tsv')) + 1
        fake = (f for f in decoys(src, {f['word'] for f in ask}) if f['key'] not in asked)
        real = PER_CHOICE - PER_CHOICE // PER_DECOY
        files = -(-len(ask) // real)
        for j in range(files):
            part = ask[len(ask) * j // files:len(ask) * (j + 1) // files]
            mix = [next(fake) for _ in range(-(-len(part) // (PER_DECOY - 1)))]
            write(f'{a.dir}/choices/in/{first + j:03}.tsv', sorted(map(question, part + mix), key=lambda r: (r[1], r[0])))
            write(f'{a.dir}/choices/decoys/{first + j:03}.tsv', [question(f) + (f['flip'],) for f in mix])
    for k, v in state.items():
        print(v, k)
    print(len(entries), 'words corrected, by', len(accepted), 'accepted fixes;', dict(collections.Counter(r[5] for r in accepted)))
    print(len(unverified), 'fixes not accepted;', dict(collections.Counter(r[5].split(':')[0] for r in unverified)))
    print(sum(p[1] != 'no answer yet' for p in problems), 'problems;', len(ask), 'fixes the second reader has not been asked about')
    fooled = collections.Counter()
    for path in glob.glob(a.dir + '/choices/decoys/*.tsv'):
        for line in open(path):
            k, *_, flip = line.rstrip('\n').split('\t')
            if k in answers:
                fooled[verdict({'flip': int(flip)}, answers[k])] += 1
    if fooled:
        print('decoys, where "new" is a mistake:', dict(fooled))


if __name__ == '__main__':
    main()
