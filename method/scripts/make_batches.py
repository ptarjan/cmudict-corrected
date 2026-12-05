"""Splits every word of the dictionary into batches/in/NNN.tsv.

The dictionary is cut alphabetically into blocks of about 100 words (never inside
a family such as gibberish / gibberish's) and the blocks are dealt out at random,
so any few batches are a random sample of the whole. The seed is fixed: a rerun
writes the same files.
"""
import os, random, re
import phones as ph
PER_BATCH, BLOCK = 1200, 100


def blocks(words):
    out = [[]]
    for w in words:
        if len(out[-1]) >= BLOCK:
            last = re.sub("'.*", '', out[-1][-1])
            if not w.startswith(last[:max(4, len(last) - 2)]):
                out.append([])
        out[-1].append(w)
    return out


def main():
    cmu = ph.load_cmu()
    bs = blocks(sorted(cmu))
    random.Random(105).shuffle(bs)
    n = round(len(cmu) / PER_BATCH)
    batches = [[] for _ in range(n)]
    for b in bs:
        min(batches, key=lambda x: sum(map(len, x))).append(b)      # the emptiest batch
    os.makedirs(ph.R + '/batches/in', exist_ok=True)
    os.makedirs(ph.R + '/batches/out', exist_ok=True)
    total = 0
    for i, b in enumerate(batches, 1):
        ws = sorted(w for block in b for w in block)
        total += len(ws)
        with open(f'{ph.R}/batches/in/{i:03}.tsv', 'w') as f:
            for w in ws:
                f.write(w + '\t' + ' | '.join(' '.join(p) for p in cmu[w]) + '\n')
    assert total == len(cmu)
    print(n, 'batches', total, 'words; sizes', min(sum(map(len, b)) for b in batches), 'to', max(sum(map(len, b)) for b in batches))


if __name__ == '__main__':
    main()
