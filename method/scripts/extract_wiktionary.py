"""Wiktionary extract -> work/kaikki.tsv: word, part of speech, tags, IPA.

Only words CMUdict has. A headword with no IPA gets one row with an empty IPA,
so its parts of speech (name or not) are still known.
"""
import gzip, json, os, re
R = os.getcwd()
words = {re.sub(r'\(\d+\)$', '', l.split(' ', 1)[0]) for l in open(R + '/sources/cmu-corrected/cmudict.dict')}
os.makedirs(R + '/work', exist_ok=True)
seen = set()
with gzip.open(R + '/sources/kaikki/english.jsonl.gz', 'rt') as f, open(R + '/work/kaikki.tsv', 'w') as out:
    for line in f:
        e = json.loads(line)
        w = e.get('word', '')
        if w.lower() not in words:
            continue
        rows = [(','.join(s.get('tags', [])), s['ipa']) for s in e.get('sounds', []) if 'ipa' in s] or [('', '')]
        for tags, ipa in rows:
            row = '\t'.join((w, e.get('pos', ''), tags, ipa.replace('\t', ' ')))
            if row not in seen:
                seen.add(row)
                out.write(row + '\n')
