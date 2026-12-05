"""Fetches every dictionary the method compares with, each into its own folder under sources/."""
import html, os, re, urllib.request
S = os.path.join(os.getcwd(), 'sources')
RAW = 'https://raw.githubusercontent.com'
FILES = {
    'cmu-corrected/cmudict.dict': RAW + '/ptarjan/cmudict-corrected/HEAD/cmudict.dict',
    'misaki/us_gold.json': RAW + '/hexgrad/misaki/main/misaki/data/us_gold.json',
    'misaki/us_silver.json': RAW + '/hexgrad/misaki/main/misaki/data/us_silver.json',
    'moby/mpron.txt': 'https://www.gutenberg.org/files/3205/files/mpron.txt',
    'subtlex/index.json': 'https://unpkg.com/subtlex-word-frequencies@2.0.0/index.json',
    'sayhow/sayhow.html': 'https://www.loc.gov/nls/who-we-are/guidelines-and-specifications/say-how/',
    'kaikki/english.jsonl.gz': 'https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl.gz',
}
for name, url in FILES.items():
    out = f'{S}/{name}'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        continue
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=40) as r, open(out + '.part', 'wb') as f:
        while b := r.read(1 << 20):
            f.write(b)
    os.rename(out + '.part', out)
    print(name, flush=True)
page = open(S + '/sayhow/sayhow.html', encoding='utf8', errors='replace').read()
text = html.unescape(re.sub('<[^>]*>', '', re.sub('<(br|/p|/li|/tr|/h[1-6])[^>]*>', '\n', page)))
open(S + '/sayhow/sayhow.txt', 'w').write('\n'.join(s.strip() for s in text.split('\n') if s.strip()))
