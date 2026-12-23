"""Step 2. Merge the four exports and remove duplicates.

Sources are read in priority order: OpenAlex, PubMed, LILACS, SciELO. A record is a duplicate if its PMID,
its DOI (lower case, without the doi.org prefix) or its title key (normalised title, first 80 characters,
plus year) was already seen. Output: work/merged.pkl, data/processed/flow.json and the deduplicated workbook.
Expected flow (2 December 2026 exports): OpenAlex 7,035 -> 6,982 unique; PubMed 4,264 (1,945 duplicates);
LILACS 646 (193); SciELO 326 (260); 9,820 unique records.
"""
import json, gzip, re, pandas as pd
from config import RAW, PROC, WORK
import common as NL


def load_openalex():
    with gzip.open(RAW / 'pathology_openalex.jsonl.gz', 'rt', encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]


def load_pubmed():
    tmp = WORK / 'pathology_pubmed.txt'
    with gzip.open(RAW / 'pathology_pubmed.txt.gz', 'rt', encoding='utf-8') as f: tmp.write_text(f.read(), encoding='utf-8')
    return NL.parse_medline(str(tmp))


if __name__ == '__main__':
    seen_p, seen_d, seen_t = set(), set(), set(); out = []; flow = {}
    for name, recs in [('OpenAlex', load_openalex()), ('PubMed', load_pubmed()),
                       ('LILACS', NL.parse_ris(str(RAW / 'pathology_lilacs_full.ris'), 'LILACS')),
                       ('SciELO', NL.parse_ris(str(RAW / 'pathology_scielo.ris'), 'SciELO'))]:
        dup = 0; kept = 0
        for r in recs:
            k = NL.tkey(r.get('title', ''), r.get('year', ''))
            p = str(r.get('pmid') or ''); d = re.sub(r'^https?://(dx\.)?doi\.org/', '', (r.get('doi') or '').strip().lower())
            if (p and p in seen_p) or (d and d in seen_d) or (len(k) > 4 and k in seen_t): dup += 1; continue
            if p: seen_p.add(p)
            if d: seen_d.add(d)
            seen_t.add(k); r['source'] = name; out.append(r); kept += 1
        flow[name] = dict(retrieved=len(recs), duplicates=dup, unique_new=kept)
    cols = ['source', 'id', 'pmid', 'doi', 'year', 'language', 'title', 'journal', 'authors', 'affiliations', 'abstract', 'type', 'desc', 'subfield', 'topic', 'arms']
    m = pd.DataFrame(out).reindex(columns=cols)
    m.to_pickle(WORK / 'merged.pkl')
    json.dump(flow, open(PROC / 'flow.json', 'w'), indent=1)
    print(flow, len(m))
