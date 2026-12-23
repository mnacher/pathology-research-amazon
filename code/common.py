"""Shared helpers: text normalisation, regional affiliation rules, record keys and parsers for MEDLINE and RIS exports."""
import re, unicodedata, collections as _col

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', str(s or '')) if not unicodedata.combining(c)).lower()

AFF = {'BR:Amazonas': r'manaus|universidade (?:federal|do estado) do amazonas', 'BR:Para': r'belem|santarem|universidade (?:federal|do estado) do para|oeste do para',
       'BR:Amapa': r'macapa|federal do amapa', 'BR:Roraima': r'boa vista|federal de roraima', 'BR:Rondonia': r'porto velho|federal de rondonia',
       'BR:Acre': r'rio branco|federal do acre', 'PE': r'iquitos|amazonia peruana', 'GF': r'cayenne|french guiana|guyane', 'SR': r'paramaribo|anton de kom',
       'GY': r'university of guyana|georgetown, guyana'}
AFFX = {k: re.compile(r'\b(?:' + v + ')') for k, v in AFF.items()}
def terr_final(r):
    t = set(x for x in str(r.territories).split(';') if x and x != 'nan'); t.discard('BR:unspecified')
    if not t:
        a = norm(r.affiliations); t = {k for k, rx in AFFX.items() if rx.search(a)}
        for c in str(r.countries).split(';'):
            if c in ('GF', 'SR', 'GY'): t.add(c)
    return ';'.join(sorted(t))


R_ = lambda *a: re.compile(r'\b(?:' + '|'.join(a) + ')', re.I)
NURS_TXT = R_(r'nurs(?:e|es|ing)\b', r'enfermag', r'enfermeir', r'enfermer', r'enfermeria', r'infirmi', r'soins infirmiers', r'verpleeg')
NURS_AFF = R_(r'nursing', r'nurse', r'enfermagem', r'enfermeria', r'soins infirmiers', r'infirmier', r'verpleegkund', r'escola de enfermagem', r'faculdade de enfermagem')
NURS_DESC = re.compile(r'\b(?:nursing|nurses?|enfermag\w*|enfermer\w*|enfermeir\w*)\b', re.I)
ECO = re.compile(r'\b(?:frogs?|anuran|turtles?|testudines|podocnemis|forest restoration|restauracao florestal|nests?|ninhos?|birds?|aves|fish(?:es)?|peixes?|primates?|bats?|morcegos?)\b')
REG_AFF = R_(r'manaus', r'belem', r'macapa', r'boa vista', r'porto velho', r'rio branco', r'santarem', r'iquitos', r'cayenne', r'paramaribo',
             r'universidade federal do (?:amazonas|para|amapa|acre|roraima|oeste do para|sul e sudeste do para|tocantins|maranhao|mato grosso)',
             r'universidade (?:do estado do (?:amazonas|para)|estadual do (?:amazonas|para|maranhao|roraima|tocantins))',
             r'universidade federal de rondonia', r'french guiana', r'guyane', r'anton de kom', r'university of guyana', r'universidad nacional de la amazonia peruana')
KIDNEY_S = R_(r'kidney', r'renal', r'nephr', r'nefro', r'nefrop', r'glomerul', r'dialys', r'dialis', r'hemodialis', r'hemodialys', r'haemodialys',
              r'\bckd\b', r'\besrd\b', r'\beskd\b', r'acute kidney injury', r'injuria renal', r'lesao renal', r'insuficiencia renal', r'rinon', r'transplante renal', r'kidney transplant')
JUNK = re.compile(r'^(?:editorial|errata|erratum|corrigendum|index|indice|sumario|expediente|apresentacao|anais|proceedings|front matter|table of contents)\b')

def tkey(title, year):
    return re.sub(r'[^a-z0-9]', '', norm(title))[:80] + str(year)[:4]

def parse_medline(path):
    out = []
    for r in re.split(r'\n(?=PMID- )', open(path, encoding='utf-8', errors='replace').read()):
        f = {}
        for tag, val in re.findall(r'^([A-Z]{2,4}) *- (.*(?:\n      .*)*)', r, re.M):
            f.setdefault(tag, []).append(re.sub(r'\s+', ' ', val))
        if 'PMID' not in f: continue
        doi = next((x.replace(' [doi]', '') for x in f.get('AID', []) + f.get('LID', []) if '[doi]' in x), '')
        ti = (f.get('TI') or [''])[0]
        if not ti or ti.startswith('[Not Available]'): ti = (f.get('TT') or [ti])[0]
        LM = {'eng': 'en', 'por': 'pt', 'spa': 'es', 'fre': 'fr', 'dut': 'nl'}
        out.append(dict(source='PubMed', id='PMID' + f['PMID'][0], pmid=f['PMID'][0], doi=doi.lower(), title=ti, abstract=' '.join(f.get('AB', [])),
                        year=(f.get('DP') or [''])[0][:4], language=LM.get((f.get('LA') or [''])[0], (f.get('LA') or [''])[0]),
                        journal=(f.get('JT') or [''])[0], authors='; '.join(f.get('FAU', [])), affiliations=' || '.join(f.get('AD', [])),
                        desc=';'.join(f.get('MH', []) + f.get('OT', [])), type=';'.join(f.get('PT', [])), countries=''))
    return out

def parse_ris(path, source):
    out, cur = [], None
    for line in open(path, encoding='utf-8-sig', errors='replace'):
        m = re.match(r'^([A-Z][A-Z0-9])  - ?(.*)', line.rstrip('\r\n'))
        if not m: continue
        t, v = m.groups()
        if t == 'TY': cur = _col.defaultdict(list); cur['TY'] = [v]
        elif cur is None: continue
        elif t == 'ER':
            g = lambda k: (cur.get(k) or [''])[0]
            out.append(dict(source=source, id=g('ID') or g('UR'), pmid='', doi=g('DO').lower(), title=g('TI') or g('T1'),
                            abstract=' '.join(cur.get('AB', [])[:1]), year=(g('PY') or g('Y1'))[:4], language=g('LA'),
                            journal=g('JO') or g('T2'), authors='; '.join(cur.get('AU', [])), affiliations=' || '.join(cur.get('AD', [])),
                            desc=';'.join(cur.get('KW', []) + cur.get('MH', [])), type=g('TY'), countries='', title2=' '.join(cur.get('TT', []))))
            cur = None
        else: cur[t].append(v)
    return out

