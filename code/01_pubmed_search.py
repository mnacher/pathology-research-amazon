"""Step 1. Run the PubMed search through NCBI E-utilities and download the MEDLINE records.

The search blocks (pathology terms P, pathology-department affiliations U, regional place names G,
regional affiliations A, homonym exclusions X and plant pathology XP) are in data/search/pubmed_query_blocks.json.
Final set = ((P AND G) OR (U AND A AND G)) NOT (X OR XP); long blocks are split to keep URLs short.
The PMIDs retrieved on 2 December 2026 are in data/search/pubmed_pmids.json and the MEDLINE file used
in the review is data/raw/pathology_pubmed.txt.gz: re-running today will give a slightly different set.
Optional: set NCBI_API_KEY in the environment for a higher rate limit.
"""
import re, json, time, os, itertools, gzip, urllib.request, urllib.parse
from config import SEARCH, RAW

B = json.load(open(SEARCH / 'pubmed_query_blocks.json', encoding='utf-8'))
P, U, G, A, X, XP = (B[k] for k in ['P', 'U', 'G', 'A', 'X', 'XP'])
E = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
KEY = os.environ.get('NCBI_API_KEY')


def get(ep, d):
    if KEY: d = dict(d, api_key=KEY)
    u = E + ep + '?' + urllib.parse.urlencode(d)
    for t in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'pathology-review'}), timeout=120).read().decode()
        except urllib.error.HTTPError as e:
            if e.code in (414, 403): raise RuntimeError(f'{e.code} len {len(u)}')
            time.sleep(2 * (t + 1))
        except Exception:
            time.sleep(2 * (t + 1))
    raise RuntimeError('E-utilities did not answer')


def ids(term):
    r = get('esearch.fcgi', {'db': 'pubmed', 'term': term, 'retmax': 9999}); time.sleep(0.4)
    c = int(re.search(r'<Count>(\d+)', r).group(1)); L = re.findall(r'<Id>(\d+)</Id>', r)
    assert c == len(L), (c, len(L), term[:80])
    return set(L)


def chunks(block, n):
    parts = [p.strip() for p in block.split(' OR ')]; k = -(-len(parts) // n)
    return [' OR '.join(parts[i:i + k]) for i in range(0, len(parts), k)]


if __name__ == '__main__':
    Pc = chunks(P, 3); Gc = chunks(G, 3) + [A]
    topic = set()
    for p, g in itertools.product(Pc, Gc): topic |= ids(f'({p}) AND ({g})')
    aff = set()
    for g in Gc: aff |= ids(f'({U}) AND ({A}) AND ({g})')
    excl = set()
    for g in Gc: excl |= ids(f'({X} OR {XP}) AND ({g})')
    final = sorted((topic | aff) - excl)
    print('topic route', len(topic), 'affiliation route', len(aff), 'excluded', len(excl & (topic | aff)), 'final', len(final))
    json.dump(final, open(SEARCH / 'pubmed_pmids_rerun.json', 'w'))
    out = []
    for i in range(0, len(final), 200):
        r = urllib.request.urlopen(E + 'efetch.fcgi', data=urllib.parse.urlencode(dict(db='pubmed', id=','.join(final[i:i + 200]), rettype='medline', retmode='text', **({'api_key': KEY} if KEY else {}))).encode(), timeout=300)
        out.append(r.read().decode()); time.sleep(0.4)
    with gzip.open(RAW / 'pathology_pubmed_rerun.txt.gz', 'wt', encoding='utf-8') as f: f.write('\n'.join(out))
