"""Compiles the data file of corrections that both Ingglish and cmudict-corrected use.

    compile.py HAND.tsv REVIEW.tsv LATER.tsv OUT.tsv     the first three are hand.tsv, review.tsv and later.tsv in this repo, OUT.tsv is packages/dictionary/scripts/corrections.tsv in the Ingglish repo

Reads HAND.tsv (words corrected by hand) and the result folder of every finished read-through: batches/
and, once it exists, second/. A read-through was judged against the published pronunciations, hand
corrections included, so where a word is in both its pronunciations are the read-through's. REVIEW.tsv
(turned-down fixes that a review used after all) overrides both. LATER.tsv (words corrected by hand
after all of that) came last, so its rows replace whatever the others say.

Columns: word, its final pronunciations, how the mistake was found, what confirmed the fix, why.
"""
import collections, os, sys
import phones as ph

RUNS = [('read-through', 'batches'), ('second look', 'second')]
DICTIONARIES = {'misaki': 'Misaki', 'moby': 'Moby', 'wikt': 'Wiktionary', 'sayhow': 'Say How'}
# Accepted fixes that turned out to make the word worse: word -> why it was dropped.
EXCLUDED = {
    'fine': 'the alternate that would go is how the Irish party Fine Gael says it, and upstream marks it so',
}


def ground(text):
    """'second reader and dictionary: misaki,wikt' -> 'second reader, Misaki, Wiktionary'."""
    reader, _, names = text.partition(' and dictionary: ')
    return ', '.join([reader] + [DICTIONARIES[n] for n in names.split(',') if n])


def unique(items):
    return '; '.join(dict.fromkeys(items))


def read(path):
    return [line.rstrip('\n').split('\t') for line in open(path)]


def compile_rows():
    rows = {w: [prons, ['hand'], ['hand'], [why]] for w, prons, why in read(sys.argv[1])[1:]}
    found = {}
    for name, folder in RUNS:
        result = f'{ph.R}/{folder}/result'
        if not os.path.exists(result + '/entries.tsv'):
            print(f'{folder}: no result yet')
            continue
        fixes = collections.defaultdict(list)
        for w, _i, _old, _new, _conf, _do, why, note in read(result + '/corrections.tsv'):
            fixes[w].append((ground(why), note))
        n = 0
        for w, _old, new in read(result + '/entries.tsv'):
            if w in EXCLUDED:
                continue
            if w in found:
                sys.exit(f'{w} is in both {found[w]} and {folder}')
            found[w], n = folder, n + 1
            row = rows.setdefault(w, [None, [], [], []])
            row[0] = new
            row[1].append(name)
            row[2] += [g for g, _ in fixes[w]]
            row[3] += [note for _, note in fixes[w]]
        print(f'{folder}: {n} words')
    for w, prons, why in read(sys.argv[2])[1:]:
        row = rows.setdefault(w, [None, [], [], []])
        row[0] = prons
        for column, value in zip(row[1:], ('review', 'review', why)):
            column.append(value)
    for w, prons, why in read(sys.argv[3])[1:]:
        rows[w] = [prons, ['hand'], ['hand'], [why]]
    return {w: (prons, ', '.join(dict.fromkeys(how)), unique(by), unique(why))
            for w, (prons, how, by, why) in rows.items()}


def main():
    rows = compile_rows()
    with open(sys.argv[4] + '.part', 'w') as f:
        f.write('word\tpronunciations\tfound by\tconfirmed by\twhy\n')
        for w in sorted(rows):
            f.write('\t'.join((w, *rows[w])) + '\n')
    os.replace(sys.argv[4] + '.part', sys.argv[4])
    print(len(rows), 'words,', len(EXCLUDED), 'excluded,', os.path.getsize(sys.argv[4]) // 1024, 'KB')


if __name__ == '__main__':
    main()
