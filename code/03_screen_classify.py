"""Step 3. Screen the merged records, assign territories, main themes and readiness levels, and export.

Screening rules, themes and TRL/SRL rules are in path_lib.py; regional place names in rules.py.
Expected result: 1,726 included records.
Outputs: work/screened.pkl, work/included.pkl, data/processed/Pathology_Amazon_Guianas_screened_classified.xlsx
"""
import json, gzip, pandas as pd
from config import RAW, PROC, WORK
import common as NL
import path_lib as P

GRP = {'Cervical cytology & HPV': 'Cervical cytology & HPV', 'Gastric cancer & H. pylori': 'Gastric cancer & H. pylori', 'Other cancers': 'Other cancers',
       'Leishmaniasis & skin infections': 'Leishmaniasis, leprosy & skin mycoses', 'Other infections': 'Other infections',
       'Forensic & autopsy pathology': 'Forensic & autopsy pathology', 'Molecular pathology & genetics': 'Molecular & diagnostic methods',
       'Services, quality & diagnostics': 'Molecular & diagnostic methods', 'Non-neoplastic organ pathology': 'Non-neoplastic organ pathology',
       'Envenomation & toxicology': 'Other', 'Other / general': 'Other'}
BANDS = ['1', '2', '3–4', '5–6', '7–9']
PLAB = ['before 1990', '1990–99', '2000–09', '2010–19', '2020–26']

if __name__ == '__main__':
    df = pd.read_pickle(WORK / 'merged.pkl').reset_index(drop=True)
    oa = {}
    with gzip.open(RAW / 'pathology_openalex.jsonl.gz', 'rt', encoding='utf-8') as f:
        for l in f:
            if l.strip():
                r = json.loads(l); oa[r['id']] = r.get('countries', '')
    df['countries'] = df.id.map(oa).fillna('')
    S = pd.DataFrame([P.screen(r) for r in df.to_dict('records')])
    df = pd.concat([df.drop(columns=[c for c in S.columns if c in df.columns]), S], axis=1)
    df.to_pickle(WORK / 'screened.pkl')
    d = df[df.included].copy()
    d['yr'] = pd.to_numeric(d.year, errors='coerce')
    d['terr2'] = d.apply(NL.terr_final, axis=1)
    d['theme'] = d.apply(P.main_theme, axis=1)
    rs = d.apply(P.readiness, axis=1); d['trl'] = [a for a, b in rs]; d['srl'] = [b for a, b in rs]
    d['group'] = d.theme.map(GRP)
    d['trlb'] = pd.cut(d.trl, [0, 1, 2, 4, 6, 9], labels=BANDS)
    d['srlb'] = pd.cut(d.srl, [0, 1, 2, 4, 6, 9], labels=BANDS)
    d['per'] = pd.cut(d.yr, [0, 1990, 2000, 2010, 2020, 2027], right=False, labels=PLAB)
    d.to_pickle(WORK / 'included.pkl')
    print('unique', len(df), 'included', len(d), 'exclusions', df[df.exclusion != ''].exclusion.value_counts().to_dict())
    out = d[['source', 'id', 'doi', 'pmid', 'year', 'language', 'title', 'journal', 'authors', 'group', 'theme', 'terr2', 'trl', 'srl', 'route']].rename(
        columns={'group': 'main_theme_group', 'terr2': 'territories'})
    out.to_excel(PROC / 'Pathology_Amazon_Guianas_screened_classified_rerun.xlsx', index=False)
