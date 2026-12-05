"""Second look: words the first reader left alone although every dictionary that has them disagrees.

Prints how many; with any argument, writes second/in/*.tsv, laid out like batches/in/. Then: the first reader with prompts/second-look.md, and
merge.py choices --dir second, the second reader, merge.py --dir second."""
import pickle, sys, glob, os, collections
import phones as ph, tiers
E = pickle.load(open(ph.R + '/work/entries.pkl', 'rb'))
touched = {l.split('\t')[0] for f in glob.glob(ph.R + '/batches/out/*.tsv') for l in open(f)}
lines = {l.split('\t')[0]: l for f in sorted(glob.glob(ph.R + '/batches/in/*.tsv')) for l in open(f)}
flag = {e['word'] for e in E if 'sources' in tiers.reasons(e)} - touched
words = [w for w in lines if w in flag]
first = {e['word'] for e in E if e['i'] == 0 and 'sources' in tiers.reasons(e)}
print(len(words), 'words;', len([w for w in words if w in first]), 'on the first pronunciation')
if len(sys.argv) > 1:
    d = ph.R + '/second'
    n = -(-len(words) // 1200)
    os.makedirs(d + '/in'); os.makedirs(d + '/out')
    for j in range(n):
        with open(f'{d}/in/{j + 1:03}.tsv', 'w') as f:
            f.writelines(lines[w] for w in words[len(words) * j // n:len(words) * (j + 1) // n])
    print(n, 'batches')
