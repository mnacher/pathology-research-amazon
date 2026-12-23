"""Screening, classification and readiness scoring for pathology research in the Amazon and the Guianas."""
import sys, re, json, pandas as pd, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from rules import geo, NOISE  # multilingual place rules from the mental health review
import common as NL
norm = NL.norm
RX = lambda *a: re.compile(r'\b(?:' + '|'.join(a) + ')')

# ---------- pathology topic
PATH_STRONG = RX(r'histopatholog', r'histopatolog', r'histopathol', r'anatomopatholog', r'anatomopatolog', r'anatomic(?:al)? pathology', r'anatomie pathologique',
                 r'anatomia patologica', r'surgical pathology', r'patologia cirurgica', r'cytopatholog', r'citopatolog', r'cytopathologie', r'dermatopatholog',
                 r'dermatopatolog', r'neuropatholog', r'neuropatolog', r'immunohistochem', r'imunohistoquim', r'imuno-histoquim', r'inmunohistoquim',
                 r'pathologists?\b', r'patologistas?\b', r'patologos?\b', r'pathologiste', r'autops', r'autopsi', r'necrops', r'post-mortem', r'postmortem',
                 r'minimally invasive tissue sampling', r'viscerotom', r'papanicolaou', r'cervical cytolog', r'citologia oncotica', r'colpocitolog',
                 r'telepatholog', r'telepatolog', r'digital pathology', r'histological (?:analysis|examination|diagnosis|findings|features)', r'tissue microarray')
PATH_TITLE = RX(r'biops', r'histolog', r'cytolog', r'citolog', r'patholog', r'patolog')
PATH_DESC = re.compile(r'patholog|patolog|autops|immunohistochem|imuno-histoquim|imunohistoquim|biops|cytodiagn|citodiagn|papanicolaou', re.I)
PATH_AFF_X = re.compile(r'plant pathol|fitopatolog|phytopathol|speech|language pathol|fonoaudiol|patologia tropical|tropical pathol|pathologie tropicale|pathologie exotique|patologia (?:animal|vegetal|veterinaria)|veterinary pathol|animal pathol|pathobiolog|forest pathol|fish pathol|aquatic|aquicult|aquacult|tropical pathology and public health|patologia tropical e saude publica')
PATH_AFF = RX(r'pathology', r'pathologie', r'patologia', r'anatomia patologica', r'anatomie pathologique', r'anatomopatologia', r'anatomie et cytologie')
# ---------- exclusions
VET = RX(r'dogs?\b', r'caes\b', r'cao\b', r'canine', r'caninos?', r'cats?\b', r'felin', r'gatos?\b', r'cattle', r'bovin', r'bovino', r'buffalo', r'bubal', r'horses?\b',
         r'equin', r'equino', r'sheep', r'ovino', r'goats?\b', r'caprino', r'swine', r'pigs?\b', r'suino', r'poultry', r'chickens?', r'galinha', r'frango', r'broiler',
         r'veterin', r'fish(?:es)?\b', r'peixes?', r'tambaqui', r'pirarucu', r'arapaima', r'colossoma', r'tilapia', r'manatees?', r'peixe-boi', r'dolphins?', r'botos?\b',
         r'turtles?', r'tartaruga', r'quelonio', r'primates?\b', r'monkeys?', r'macacos?', r'saimiri', r'aotus', r'sloths?', r'preguica', r'bats?\b', r'morcegos?',
         r'rodents?', r'roedores', r'birds?\b', r'aves\b', r'snakes? (?:species|specimens)', r'wild animals?', r'animais silvestres', r'wildlife', r'jaguars?',
         r'crocodil', r'quatro patas', r'glanders', r'mormo\b', r'burkholderia mallei', r'clinica veterinaria', r'hepatozoon', r'animais domesticos', r'caiman', r'jacare', r'frogs?\b', r'anuran', r'shrimps?', r'camarao', r'oysters?', r'bees?\b')
EXPER = RX(r'rats?\b', r'ratos?\b', r'mice\b', r'mouse\b', r'camundongos?', r'murine', r'wistar', r'swiss mice', r'balb/c', r'c57bl', r'hamsters?', r'guinea pigs?',
           r'rabbits?', r'coelhos?', r'zebrafish', r'in vivo model', r'animal model', r'modelo animal')
HUMAN = RX(r'patients?', r'pacientes?', r'humans?\b', r'women', r'mulheres', r'men\b', r'children', r'criancas', r'adults?', r'case report', r'relato de caso',
           r'autops', r'necropsias? (?:de|in) (?:humanos|patients)', r'individuals', r'subjects', r'participants', r'population')
PLANT = RX(r'plant pathogen', r'phytopath', r'fitopatolog', r'plant disease', r'doenca de plantas', r'fungal pathogen of', r'cultivars?', r'cacau', r'cacao',
           r'theobroma', r'acai', r'euterpe', r'cupuacu', r'seedlings?', r'mudas', r'leaf spot', r'mancha foliar', r'crops?\b', r'soybean', r'soja\b', r'banana\b', r'pepper',
           r'pimenta-do-reino', r'piper nigrum', r'rubber tree', r'leaf', r'leaves', r'folhas?', r'avocado', r'persea', r'fruits?\b', r'colletotrichum', r'fusarium', r'phytophthora', r'ceratocystis', r'seringueira', r'hevea', r'forest species', r'especies florestais', r'wood\b', r'madeira')
PATH_WEAK = RX(r'lesions?', r'lesao', r'lesoes', r'tumou?rs?', r'tumores', r'neoplas', r'carcinom', r'lymphom', r'linfom', r'sarcom', r'biops', r'histolog', r'histopat', r'cytolog', r'citolog', r'patholog', r'patolog', r'necros', r'necrot', r'granulom', r'morpholog', r'morfolog', r'dysplas', r'displas', r'hyperplas', r'hiperplas', r'immunohistochem', r'imuno-?histoquim', r'tissue', r'tecido', r'autops', r'necrops')
JUNK = re.compile(r'^(?:editorial|errata|erratum|corrigendum|index|indice|sumario|expediente|apresentacao|anais|proceedings|front matter|table of contents|resumos)\b')
REG_AFF = NL.REG_AFF


def screen(r):
    ttl = norm(str(r.get('title', '')) + ' ' + str(r.get('title2', '') or ''))
    ab = norm(r.get('abstract', '') or '')
    aff = norm(r.get('affiliations', '') or '')
    desc = str(r.get('desc', '') or '')
    sub = str(r.get('subfield', '') or '')
    rec = dict(title=r.get('title', ''), title2=r.get('title2', '') or '', abstract=r.get('abstract', '') or '', kw=desc, mesh='')
    terr, gen, noise, t2 = geo(rec)
    topic_title = bool(PATH_STRONG.search(ttl) or PATH_TITLE.search(ttl))
    topic_ab = len(PATH_STRONG.findall(ab)) >= 2
    topic_desc = bool(PATH_DESC.search(desc)) and bool(PATH_STRONG.search(ttl + ' ' + ab))
    topic_sub = sub == 'Pathology and Forensic Medicine'
    topic = topic_title or topic_ab or topic_desc or topic_sub
    auths = [a for a in re.split(r'\|\||;', aff) if a.strip()] if aff else []
    def ispath(a): return bool(PATH_AFF.search(a)) and not PATH_AFF_X.search(a)
    path_author = any(ispath(a) for a in auths)
    reg_path_author = any(ispath(a) and REG_AFF.search(a) for a in auths) or (path_author and bool(re.search(r'\b(?:GF|SR|GY)\b', str(r.get('countries', '')))) and bool(re.search(r'cayenne|guyane|french guiana|paramaribo|suriname|georgetown', aff)))
    place_text = bool(terr) or gen
    reg_author = (bool(REG_AFF.search(aff)) or bool(re.search(r'\b(?:GF|SR|GY)\b', str(r.get('countries', ''))))) and not re.search(r'portugal|leiria', aff)
    head = ttl + ' ' + ab[:600]
    vet = bool(VET.search(head)) and not bool(re.search(r'\b(?:patients?|pacientes?|humans?|women|mulheres|children|criancas)\b', ttl))
    exper = bool(EXPER.search(head)) and not bool(re.search(r'\b(?:patients?|pacientes?|humans?|women|mulheres|children|criancas|case report|relato de caso)\b', ttl))
    plant = bool(PLANT.search(ttl)) and not bool(HUMAN.search(ttl))
    junk = bool(JUNK.match(norm(str(r.get('title', ''))).strip())) or not str(r.get('title', '')).strip()
    excl = 'veterinary/animal' if vet else 'experimental animal' if exper else 'plant' if plant else 'place homonym' if noise else 'front matter' if junk else ''
    weak = bool(PATH_WEAK.search(ttl + ' ' + ab))
    inc = ((topic and (place_text or reg_author)) or ((reg_path_author or (path_author and place_text)) and weak)) and not excl
    return dict(included=inc, exclusion=excl, topic=topic, path_author=path_author, place_text=place_text, regional_author=reg_author,
                territories=';'.join(sorted(terr)), route='both' if topic and path_author else 'pathologist author' if path_author else 'pathology topic', reg_path_author=reg_path_author)


# ---------- themes (main theme = most matches, title counted twice)
THEMES = [
    ('Cervical cytology & HPV', r'cervical|cervix|colo do utero|colo uterino|cuello uterino|uterine cervi|papanicolaou|citologia oncotica|colpocitolog|\bhpv\b|papillomavirus|papilomavirus|\bcin\b|\bnic\b|intraepitelial|intraepithelial|squamous intraepithelial'),
    ('Gastric cancer & H. pylori', r'gastric|stomach|estomago|gastrico|gastrica|gastrite|gastritis|helicobacter|h\. pylori|pylori|esophag|esofag'),
    ('Other cancers', r'cancer|neoplas|tumou?r|tumores|carcinom|lymphom|linfom|leukem|leucem|sarcom|melanom|adenocarcinom|malign|metasta|oncolog|breast|mama\b|prostat|thyroid|tireoid|colorectal|hepatocellular|retinoblastom|neuroblastom|glioma|meningioma'),
    ('Leishmaniasis & skin infections', r'leishman|leprosy|hansen|lepra|mycobacterium leprae|buruli|ulcerans|chromoblastomycos|cromoblastomicose|lobomycos|lobomicose|jorge lobo|paracoccidioid|sporotrich|esporotric'),
    ('Other infections', r'\bhiv\b|aids\b|histoplasm|cryptococ|tubercul|malaria|plasmodium|dengue|zika|chikungunya|yellow fever|febre amarela|hepatitis|hepatite|delta virus|\bhdv\b|\bhbv\b|\bhcv\b|chagas|trypanosom|toxoplasm|schistosom|covid|sars-cov|leptospir|rabies|raiva|oropouche|arbovir|hantavir|htlv|mycos|micose|fung|bacteri|infecc|infection|virus|viral|parasit'),
    ('Envenomation & toxicology', r'snake|snakebite|ofid|serpent|bothrops|lachesis|crotal|venom|veneno|envenom|scorpion|escorpi|mercury|mercurio|methylmercury|toxic|intoxica|poison'),
    ('Forensic & autopsy pathology', r'forensic|forense|medico-?legal|medicolegal|death investigation|causes? of death|causas? de (?:morte|obito)|autops|necrops|post-mortem|postmortem|viscerotom|minimally invasive tissue|sudden death|morte subita|homicid|suicid|violent death'),
    ('Molecular pathology & genetics', r'gene expression|expressao gen|mutation|mutac|polymorphism|polimorfism|genotyp|genetic|genet|genomic|genomica|methylation|metilac|microrna|mirna|sequencing|sequenciament|ancestry|ancestralidade|biomarker|biomarcador|copy number|chromosom|cromossom|cytogenet|citogenet|molecular'),
    ('Services, quality & diagnostics', r'telepatholog|telepatolog|digital pathology|whole slide|artificial intelligence|machine learning|deep learning|quality control|controle de qualidade|quality assurance|external quality|turnaround|laboratory service|servico de patologia|laboratorio de patologia|frozen section|congelac|concordance|concordancia|interobserver|interobservador|diagnostic accuracy|acuracia|accuracy|sensitivity|sensibilidade|specificity'),
    ('Non-neoplastic organ pathology', r'kidney|renal|glomerul|nefr|nephr|liver|figado|hepat|cirrho|heart|cardiac|cardi|myocard|lung|pulmon|placent|bone\b|osseo|skin\b|pele\b|dermat|brain|cerebr|neuro|thyroid|tireoid|endometri|ovar|uter|testic|prostat|muscle|muscul|vascul|arter'),
]
THX = [(a, re.compile(r'\b(?:' + v + ')')) for a, v in THEMES]
ORDER = [a for a, _ in THEMES] + ['Other / general']


def main_theme(r):
    t = norm(str(r.title) + ' ' + str(r.title) + ' ' + str(r.get('title2', '') or '') + ' ' + str(r.abstract))
    sc = [(len(rx.findall(t)), -i, a) for i, (a, rx) in enumerate(THX)]
    b = max(sc)
    return b[2] if b[0] > 0 else 'Other / general'


# ---------- readiness levels
# TRL adapted for health research (as in the dermatology and histoplasmosis analyses)
TRL_RULES = [
    (9, r'national (?:screening )?program(?:me)?s? (?:scale|expan|roll)|scale-?up|nationwide implementation|implementad[oa] em (?:todo|larga escala)|routine use across'),
    (8, r'routine (?:clinical )?(?:practice|care|use|screening)|rotina|programa (?:nacional|municipal|estadual) de rastreamento|screening program(?:me)?|program(?:me)? evaluation|avaliacao do programa|implementation of|implantacao d[oe]|effectiveness in (?:routine|real)|real-world|vida real|quality (?:control|assurance) of (?:the )?(?:screening|cytolog|program)|controle de qualidade'),
    (7, r'randomi[sz]ed|ensaio clinico|clinical trial|ensayo clinico|prospective (?:multicent|interventional)'),
    (6, r'pilot|piloto|feasibility|viabilidade|factibilidad|proof of implementation|deployment|implantacao piloto|field (?:evaluation|test)|point-of-care|telepatholog|telepatolog'),
    (5, r'diagnostic accuracy|acuracia|accuracy|sensitivity|sensibilidade|specificity|especificidade|validation|validacao|validacion|validated|concordance|concordancia|agreement|interobserver|interobservador|kappa|comparison of (?:methods|techniques|tests)|comparacao entre (?:metodos|tecnicas)|receiver operating|\broc\b|positive predictive|valor preditivo|gold standard|padrao-ouro|performance of'),
    (4, r'development of a (?:new|novel)|novel (?:assay|method|technique)|new (?:assay|method|technique|protocol)|standardi[sz]ation|padronizacao|we (?:developed|designed|propose) a|desenvolvimento de (?:um|uma) (?:metodo|tecnica|protocolo|ensaio)|optimi[sz]ation|otimizacao'),
    (3, r'in vitro|cell lines?|linhagens? celular|cultured cells|cell culture|cultura celular|xenograft|organoid|ex vivo|antiproliferat|cytotoxic(?:ity)? (?:assay|activity)|citotoxicidade'),
    (2, r'risk factors?|fatores? de risco|factores? de riesgo|associat|associac|asociac|correlat|correlac|predict|prognos|survival|sobrevida|gene expression|expressao|mutation|mutac|polymorphism|polimorfism|genotyp|methylation|metilac|immunolog|imunolog|cytokine|citocin|pathogenesis|patogenese|patogenia|mechanism|mecanismo|biomarker|biomarcador|molecular|profile|perfil (?:molecular|imuno)|odds ratio|hazard'),
]
SRL_RULES = [
    (9, r'national (?:policy|program(?:me)?) (?:implemented|adopted)|scale-?up|adopted nationally|politica nacional implementada'),
    (8, r'guidelines?|diretrizes?|guias? de pratica|consensus|consenso|recommendations? for (?:the )?(?:management|diagnosis|screening)|recomendacoes|national strategy|estrategia nacional|protocolo clinico'),
    (7, r'program(?:me)? evaluation|avaliacao do programa|evaluation of the (?:screening|cervical|cancer) program|implementation (?:research|outcomes|evaluation)|implementacao|implantacao d[oe]|real-world|routine screening program|rastreamento organizado|organized screening'),
    (6, r'intervention (?:study|program)|intervencao|community-based (?:intervention|screening)|mobile (?:unit|clinic|screening)|unidade movel|outreach|self-sampl|autocoleta|auto-coleta|telepatholog|telepatolog|telemedicine|telemedicina|health education intervention|acao educativa'),
    (5, r'pilot|piloto|feasibility|viabilidade|acceptability|aceitabilidade|stakeholders?|co-design|participatory|participativ|community (?:engagement|participation)|engajamento'),
    (4, r'knowledge,? attitudes?|conhecimentos?,? atitudes?|conocimientos|perceptions?|percepc|practices of (?:health|professionals)|survey of (?:pathologists|professionals|laboratories)|questionnaire|questionario|health professionals|profissionais de saude|access to (?:diagnosis|care|pathology)|acesso (?:ao|a) (?:diagnostico|servico)|barriers?|barreiras|delay|atraso|turnaround|tempo de espera|coverage|cobertura|adherence|adesao'),
    (3, r'indigenous|indigena|amerindian|riverine|ribeirinh|quilombol|maroon|gold miners?|garimp|migrants?|migrantes|prison|prisional|vulnerab|inequalit|desigualdad|disparit|rural|remote|isolated|isolad|low-income|baixa renda|socioeconomic|socioeconomic|underserved'),
    (2, r'incidence|incidencia|prevalence|prevalencia|burden|carga|mortality|mortalidade|mortalidad|frequency|frequencia|epidemiolog|population-based|base populacional|registry|registro|trends?|tendencia|public health|saude publica|salud publica'),
]
TRX = [(lvl, re.compile(r'\b(?:' + p + ')')) for lvl, p in TRL_RULES]
SRX = [(lvl, re.compile(r'\b(?:' + p + ')')) for lvl, p in SRL_RULES]
REVIEW = re.compile(r'\b(?:review|revisao|revision|meta-analys|metanalis|overview|state of the art)\b')
CASE = re.compile(r'\b(?:case report|relato de caso|reporte de caso|a case of|um caso de|un caso de|case series|serie de casos|cas clinique)\b')


def readiness(r):
    t = norm(str(r.title) + ' ' + str(r.abstract))
    tt = norm(str(r.title))
    # levels 7-9 must show in the title (abstracts often mention guidelines or routine care in passing)
    trl = next((lvl for lvl, rx in TRX if rx.search(tt if lvl >= 7 else t)), 1)
    srl = next((lvl for lvl, rx in SRX if rx.search(tt if lvl >= 7 else t)), 1)
    # case reports stay descriptive unless they report a validated tool
    if CASE.search(tt) and trl > 2: trl = 1
    if CASE.search(tt) and srl > 2: srl = 1
    # reviews summarise, they do not move readiness: cap at the level they describe, at most 5
    if REVIEW.search(tt): trl, srl = min(trl, 5), min(srl, 5)
    return trl, srl
