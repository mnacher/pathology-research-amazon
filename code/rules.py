"""Screening and classification rules: geography, mental health relevance, category, topics, populations."""
import re, unicodedata

def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFKD', str(s or '')) if not unicodedata.combining(c)).lower()
    return re.sub(r'[‐-―]', '-', s)

def R(*alts):
    return re.compile(r'\b(?:' + '|'.join(alts) + r')', re.I)

# ------------------------------------------------------------------ geography
NOISE = R(r'amazon mechanical turk', r'mechanical turk', r'mturk', r'amazon web services', r'amazon\.com', r'amazon gift',
          r'amazon (?:prime|alexa|echo|fresh|kindle)', r'amazon (?:product|customer|review|marketplace|vouchers?)',
          r'amazon syndrome', r'amazon parrot', r'amazona (?:aestiva|amazonica|ochrocephala|auropalliata|oratrix|ventralis)',
          r'cayenne pepper', r'capsicum', r'pimenta de caiena')
OUTSIDE = R(r'santarem and leiria', r'leiria', r'politecnico de santarem', r'polytechnic (?:institute )?of santarem', r'santarem,? portugal',
            r'beni[- ]?suef', r'beni[- ]?mellal', r'beni[- ]?abbes', r'mato grosso do sul', r'boa vista,? cab', r'cabo verde', r'cape verde', r'ciudad bolivar,? bogota', r'bogota')

T = {  # territory -> patterns on normalised text
 'BR:Amazonas': [r'manaus', r'sao gabriel da cachoeira', r'tefe\b', r'parintins', r'itacoatiara', r'coari\b', r'tabatinga', r'estado do amazonas',
                 r'amazonas state', r'state of amazonas', r'amazonas,? brazil', r'amazonas,? brasil', r'alto solimoes', r'rio negro,? amazonas'],
 'BR:Para': [r'para state', r'state of para\b', r'estado do para\b', r'para,? brazil', r'para,? brasil', r'belem', r'santarem', r'maraba\b',
             r'altamira', r'tapajos', r'marajo', r'ananindeua', r'castanhal', r'tucurui', r'paragominas', r'sudeste paraense', r'nordeste paraense'],
 'BR:Acre': [r'estado do acre', r'acre state', r'state of acre', r'acre,? brazil', r'acre,? brasil', r'rio branco', r'cruzeiro do sul,? acre', r'acreano'],
 'BR:Amapa': [r'amapa', r'macapa', r'oiapoque'],
 'BR:Rondonia': [r'rondonia', r'porto velho', r'ji-?parana'],
 'BR:Roraima': [r'roraima', r'boa vista', r'yanomami'],
 'BR:Mato Grosso': [r'mato grosso(?! do sul)', r'cuiaba', r'rondonopolis', r'xingu'],
 'BR:Maranhao': [r'maranhao', r'sao luis', r'imperatriz', r'maranhense'],
 'BR:Tocantins': [r'tocantins', r'araguaina', r'palmas,? (?:to|tocantins)'],
 'BR:unspecified': [r'amazonia legal', r'legal amazon', r'brazilian amazon', r'amazonia brasileira', r'amazonia brasilena', r'north(?:ern)? (?:region of )?brazil',
                    r'regiao norte', r'norte do brasil', r'brazilian north'],
 'PE': [r'iquitos', r'loreto', r'ucayali', r'pucallpa', r'madre de dios', r'puerto maldonado', r'peruvian amazon', r'amazonia peruana',
        r'selva peruana', r'tarapoto', r'takiwasi', r'moyobamba', r'yurimaguas', r'san martin,? peru', r'chachapoyas', r'bagua', r'satipo', r'amazonas,? peru'],
 'CO': [r'putumayo', r'caqueta', r'guainia', r'vaupes', r'guaviare', r'leticia,? (?:amazonas|colombia)', r'colombian amazon', r'amazonia colombiana', r'mocoa', r'amazonas,? colombia'],
 'EC': [r'ecuadorian amazon', r'amazonia ecuatoriana', r'amazon(?:ian)? (?:region of )?ecuador', r'napo\b', r'pastaza', r'provincia de orellana', r'orellana province',
        r'francisco de orellana', r'sucumbios', r'morona santiago', r'zamora chinchipe', r'lago agrio', r'puyo\b', r'achuar', r'waorani|huaorani'],
 'BO': [r'departamento del? beni', r'beni department', r'beni,? bolivia', r'beni bolivia', r'riberalta', r'departamento de pando', r'pando,? bolivia',
        r'cobija', r'bolivian amazon', r'amazonia boliviana', r'tsimane', r'chimane', r'trinidad,? bolivia'],
 'VE': [r'estado bolivar', r'bolivar state', r'state of bolivar', r'ciudad bolivar', r'delta amacuro', r'puerto ayacucho', r'venezuelan amazon',
        r'amazonia venezolana', r'amazonas,? venezuela', r'gran sabana', r'warao', r'yanomami,? venezuela'],
 'GF': [r'french guian', r'french guyan', r'guyane', r'guiana francesa', r'guayana francesa', r'cayenne', r'kourou', r'saint[- ]laurent[- ]du[- ]maroni',
        r'maripasoula', r'camopi', r'trois[- ]sauts', r'remire', r'matoury', r'apatou', r'grand[- ]santi', r'papaichton', r'wayampi|wayana|teko\b|emerillon'],
 'SR': [r'suriname', r'surinam\b', r'surinaam', r'paramaribo', r'nickerie', r'marowijne', r'brokopondo', r'moengo', r'saramacca'],
 'GY': [r'guyana', r'guyanese', r'georgetown,? guyana', r'berbice', r'essequibo', r'rupununi', r'lethem', r'linden,? guyana'],
}
TRX = {k: R(*v) for k, v in T.items()}
GENERIC = R(r'amazon', r'amazonia', r'amazonie', r'guiana shield', r'guyana shield', r'escudo guianes', r'guianas', r'pan-?amazon')
AMAZONAS = R(r'amazonas')
DIASPORA_PLACE = R(r'netherlands', r'dutch', r'amsterdam', r'rotterdam', r'the hague', r'utrecht', r'london', r'united kingdom', r'england',
                   r'new york', r'toronto', r'canada', r'united states', r'u\.s\.', r'holland', r'nederland', r'europe')
DIASPORA_ETH = R(r'surinamese', r'surinam', r'surinaam', r'hindostan', r'guyanese', r'hindustani', r'caribbean', r'antillean', r'afro-surinam', r'creole', r'maroon')
REGIONAL_SETTING = R(r'paramaribo', r'in suriname', r'in guyana', r'georgetown', r'nickerie', r'in french guiana', r'cayenne')
PLANT = R(r'ayahuasca', r'banisteriopsis', r'psychotria viridis', r'dimethyltryptamine', r'\bdmt\b', r'harmine', r'harmaline', r'santo daime',
          r'uniao do vegetal', r'kambo', r'phyllomedusa', r'amazonian (?:plant|medicin|brew|beverage|tea|psychoactive|shamanic)', r'hoasca', r'yage\b')

def text_of(r):
    return ' '.join([r['title'], r['title2'], r['abstract'], r['kw']])

def geo(r):
    raw = text_of(r); t = norm(raw)
    if r.get('mesh'): t += ' ' + norm(r['mesh'])
    t2 = OUTSIDE.sub(' ', NOISE.sub(' ', t))
    terr = {k for k, rx in TRX.items() if rx.search(t2)}
    if re.search(r'\bPará\b', raw): terr.add('BR:Para')
    # Amazonas without a Brazilian marker -> Peru / Colombia / Venezuela if those are named
    if AMAZONAS.search(t2) and not terr & {'BR:Amazonas'}:
        if re.search(r'\bperu', t2): terr.add('PE')
        elif re.search(r'\bcolombi', t2): terr.add('CO')
        elif re.search(r'\bvenezuel', t2): terr.add('VE')
        else: terr.add('BR:Amazonas')
    # French Guyana must not count as Guyana
    if 'GY' in terr and not re.search(r'(?<!french )(?<!french-)guyan(?!e)', re.sub(r'french guyan\w*', ' ', t2)):
        terr.discard('GY')
    gen = bool(GENERIC.search(t2))
    return terr, gen, bool(NOISE.search(t)), t2

# ------------------------------------------------------------------ mental health relevance
STRONG = {  # concept -> pattern (multilingual, normalised text)
 'mental health': r'mental health|saude mental|salud mental|sante mentale|mental illness|doenca mental|enfermedad mental|maladie mentale|mental disorder|transtornos? mentai?s?|trastornos? mentales?|troubles? mentaux|trouble psychique|psychiatric|psychiatry|psiquiatri|psychiatri|psiquiatric',
 'depression': r'depress(?:ion|ive|ao|ion|iva|ivo|ivos)|depressao|depresion',
 'anxiety': r'anxiety|anxious|ansiedade|ansiedad|anxiete|panic disorder|transtorno de panico|phobi|fobia',
 'suicide': r'suicid|self-harm|self harm|self-injur|autolesi|autoagress|autoextermin|lesion autoinfligida',
 'substance': r'substance use|substance abuse|substance-related|drug use|drug abuse|drug users?|drug addict|uso de (?:drogas|substancias|alcool|crack)|consumo de (?:drogas|alcohol|sustancias|alcool)|abuso de (?:alcool|alcohol|drogas|sustancias)|alcohol use|alcohol abuse|alcohol dependen|harmful drinking|binge drinking|addict|adiccion|dependencia quimica|drogadic|toxicoman|alcoolisme|alcohol use disorder|problem drinking|consumo problematico|usuarios? de (?:alcool|drogas|crack)|alcool e (?:outras )?drogas|alcohol y (?:otras )?drogas|narcotic',
 'psychosis': r'schizophren|esquizofren|schizo|psychos[ie]s|psicos[ie]s|psychotic|psicotic|bipolar|mania\b|maniac',
 'ptsd': r'ptsd|post-?traumatic|pos-?traumatic|postraumat|psychotrauma|psychological trauma|trauma psicolog|tept\b',
 'stress': r'psychological stress|perceived stress|estresse|estres\b|stress psycholog|emotional stress|occupational stress|job stress|work stress|burnout|burn-out|esgotamento profissional|sindrome de burnout|psychological distress|mental distress|sofrimento psiquico|sofrimento psicologico|sofrimento mental|malestar psicologico|common mental disorder|transtornos mentais comuns|resilien',
 'dementia': r'dementia|demencia|alzheimer|cognitive (?:decline|impairment)|declinio cognitivo|deterioro cognitivo|comprometimento cognitivo',
 'neurodev': r'autis|attention deficit|adhd|tdah|hyperactiv|hiperativ|intellectual disabilit|deficiencia intelectual|neurodevelopment|neurodesenvolv|neurocognit|neuropsycholog|neuropsicolog|cognitive (?:function|performance|development|deficit)|desenvolvimento (?:infantil|cognitivo)|child development|desarrollo infantil',
 'psychosocial': r'psychosocial|psicossocia|psicosocia',
 'psychology': r'psychotherap|psicoterap|psychological|psicologic|psycholog|psicolog|counsel+ing|aconselhamento|mental wellbeing',
 'psychoanalysis': r'psicanal|psychoanal|psicoanal|psychanal',
 'madness': r'loucura|louco|locura|folie\\b|insanity|madness|alienad',
 'eating/sleep': r'eating disorder|transtornos? alimentar|anorexia nervosa|bulimi|insomnia|insonia|sleep disorder',
 'ayahuasca/psychedelic': r'psychedelic|psicodelic|hallucinogen|alucinogen|entheogen|enteogen',
}
STRONGX = {k: re.compile(r'\b(?:' + v + ')', re.I) for k, v in STRONG.items()}
WEAK = re.compile(r'\b(?:well-?being|wellbeing|bem-estar|bienestar|bien-etre|mood|humor\b|emotion|emocion|emocao|smok|tabag|tabac|alcoholism|alcoolismo|alcoholismo|violen|cocain|crack\b|stress\b)', re.I)
PHYS_STRESS = re.compile(r'\b(?:oxidative|nitrosative|heat|thermal|water|osmotic|abiotic|hydric|drought|salt|metabolic|shear|mechanical) stress|estresse (?:oxidativo|termico|hidrico)|estres (?:oxidativo|termico|hidrico)', re.I)
MESH_MH = re.compile(r'Mental Disorders|Mental Health|Depress|Anxiety|Suicid|Self-Injur|Stress, Psychological|Substance-Related|Alcoholism|Alcohol Drinking|Psychiatr|Schizophren|Psychotic|Bipolar|Stress Disorders|Dementia|Alzheimer|Autis|Attention Deficit|Burnout|Psychological Distress|Psychotherapy|Mental Health Services|Neurodevelopmental|Cognitive Dysfunction|Hallucinogens|Banisteriopsis', re.I)

def concepts(text):
    t = PHYS_STRESS.sub(' ', text)
    return {k for k, rx in STRONGX.items() if rx.search(t)}

TITLE_WB = re.compile(r'\b(?:well-?being|wellbeing|bem-estar|bienestar|bien-etre|happiness|felicidade|stress\b|estresse|estres\b)', re.I)
SOFT = {'psychology', 'psychosocial'}
JUNK = re.compile(r'^(?:letter from the editor|editorial|not informed|book review|reviews?\b|errata|erratum|corrigendum|index|indice|sumario|summary of|abstracts?\b|anais|proceedings)|must read before|official website|\(warning\)|buy now|order now', re.I)

def mh(r):
    ti = norm(r['title'] + ' ' + r['title2']); ab = norm(r['abstract'])
    if JUNK.search(norm(r['title']).strip()): return False, ''
    tclean = PHYS_STRESS.sub(' ', ti)
    ct = concepts(ti); ca = concepts(ab)
    if ct - SOFT or TITLE_WB.search(tclean):
        return True, 'title'
    if ct & SOFT and len(ca - SOFT) >= 2:
        return True, 'title'
    if len(ca - SOFT) >= 2:
        return True, 'abstract'
    if r.get('mesh') and MESH_MH.search(r['mesh']) and len(ca) >= 1:
        return True, 'mesh'
    kw = norm(r.get('kw', ''))
    if kw and concepts(kw) - SOFT and len(ca) >= 1:
        return True, 'keywords'
    return False, ''

def category(r, terr, gen, t2):
    """region | diaspora | plant | none"""
    specific = {x for x in terr}
    if DIASPORA_PLACE.search(t2) and DIASPORA_ETH.search(t2) and not REGIONAL_SETTING.search(t2) and not (specific - {'SR', 'GY'}):
        return 'diaspora'
    if PLANT.search(t2) and not specific:
        return 'plant'
    if specific or gen:
        return 'region'
    return 'none'

# ------------------------------------------------------------------ topics and populations (non-exclusive)
TOPICS = {
 'Depression & anxiety': r'depress|ansiedad|ansiedade|anxi|panic|panico|fobi|phobi|common mental disorder|transtornos mentais comuns',
 'Suicide & self-harm': r'suicid|self-harm|self harm|self-injur|autolesi|autoagress|autoextermin',
 'Alcohol & substance use': r'alcohol|alcool|alcoh|drug use|drug abuse|drug user|substance|substancia|sustancia|drogas?\b|cocain|crack\b|cannabis|marijuana|maconha|tobacco|tabag|tabac|smok|fumante|addict|adicc|dependencia quimica|binge|inhalant|solvent',
 'Psychosis & bipolar': r'schizophren|esquizofren|psychos[ie]s|psicos[ie]s|psychotic|psicotic|bipolar|mania\b',
 'Trauma, violence & PTSD': r'ptsd|post-?traumatic|pos-?traumatic|postraumat|trauma|violen|abuse[ds]? (?:child|sexual)|sexual abuse|abuso sexual|maltrat|bullying|assault|homicid|torture',
 'Child development & neurocognition': r'child development|desenvolvimento infantil|desarrollo infantil|neurodevelop|neurodesenvolv|cognit|autis|adhd|tdah|attention deficit|hyperactiv|hiperativ|intellectual disabilit|deficiencia intelectual|learning disab|neuropsych|neuropsic|iq\b|school performance|desempenho escolar',
 'Dementia & ageing': r'dementia|demencia|alzheimer|elderly|older adult|idos[oa]s?\b|ancian|ageing|aging|envelhec|envejec|cognitive decline|declinio cognitivo',
 'Mercury & neurotoxicity': r'mercury|mercurio|methylmercury|metilmercurio|neurotox|lead exposure|chumbo|pesticide|agrotox|plaguicid',
 'Ayahuasca & psychedelics': r'ayahuasca|psychedelic|psicodelic|hallucinogen|alucinogen|dmt\b|dimethyltryptamine|santo daime|uniao do vegetal|banisteriopsis|harmine|entheogen|hoasca',
 'Stress, well-being & psychosocial': r'stress|estresse|estres\b|well-?being|wellbeing|bem-estar|bienestar|bien-etre|quality of life|qualidade de vida|calidad de vida|psychosocial|psicossocia|psicosocia|distress|sofrimento|burnout|burn-out|resilien|happiness|felicidade|satisfaction|satisfacao',
 'Perinatal & maternal mental health': r'perinatal|postpartum|post-partum|pos-?parto|postparto|puerper|pregnan|gestant|gravid|embaraz|maternal depress|prenatal|antenatal|pre-?natal',
 'Mental health services & care': r'mental health service|servicos de saude mental|servicios de salud mental|caps\b|centro de atencao psicossocial|psychosocial care center|primary care|atencao basica|atencao primaria|atencion primaria|health service|treatment gap|psychiatric hospital|hospital psiquiatrico|psychiatric care|reforma psiquiatrica|psychiatric reform|mental health care|cuidado em saude mental|mental health professional|profissionais de saude mental|rede de atencao psicossocial|raps\\b|matriciamento|psychiatric (?:ward|unit|emergenc)|internacao psiquiatrica|psychopharmac|psicofarmac|antidepressant|antidepressiv|access to mental health care|acesso aos servicos de saude mental',
 'Infection-related (HIV, malaria, etc.)': r'\bhiv\b|aids\b|sida\b|malaria|leishmani|tuberculos|leprosy|hanseni|covid|sars-cov|zika|dengue|chagas|syphilis|sifilis|hepatitis|hepatite|infect|scorpion|escorpi|snakebite|ofidi',
 'Traditional medicine & ethnopharmacology': r'traditional medicine|medicina tradicional|ethnobotan|etnobotan|ethnopharmac|etnofarmac|medicinal plant|plantas? medicinais|plantas? medicinales|shaman|xama|chaman|curandeir|healer|herbal|fitoterap|phytother|plant extract|extrato|extracto',
}
POPS = {
 'Indigenous peoples': r'indigen|amerindian|ameríndio|amerindio|native american|first nation|tribe|tribal|etnia|aldeia|aldea|yanomami|tsimane|achuar|awajun|shipibo|ticuna|tikuna|wayana|wayampi|teko\b|kalina|karipuna|munduruku|kayapo|xavante|guarani|warao|matsigenka|asurini|parakana|baniwa|wapishana|macushi|makushi|lokono|arawak',
 'Maroon & riverine communities': r'maroon|quilombo|quilombola|ribeirinh|riverine|riverside|ribereñ|ribereno|bushinengue|businenge|ndjuka|aluku|saramaka|saamaka|paramaka|caboclo',
 'Migrants': r'migra|immigra|imigra|refugee|refugiad|displaced|deslocad|desplazad|diaspora|venezuelan (?:migrant|refugee)|haitian',
 'Gold miners': r'gold min|garimp|artisanal (?:and small-scale )?min|small-scale min|mineiros|mineros|orpaill|gold-?min|mining communit',
 'Children & adolescents': r'child|crianc|nin[oa]s?\b|infan|adolesc|youth|young people|jovens|jovenes|student|estudante|estudiante|school|escola|escuela|pupil|teen|juvenil',
 'Women & mothers': r'women|woman|mulher|mujer|femme|mother|mae\b|maes\b|madre|maternal|gestant|pregnan|gravid|female|feminin|girls',
 'Prisoners': r'prison|inmate|prisoner|detainee|detent|incarcerat|presidio|prisional|carcel|penitenci|correctional|privados de liberdade|privacao de liberdade',
}
TOPX = {k: re.compile(r'\b(?:' + v + ')', re.I) for k, v in TOPICS.items()}
POPX = {k: re.compile(r'\b(?:' + v + ')', re.I) for k, v in POPS.items()}

CHECKTAGS = {'female', 'male', 'humans', 'adult', 'aged', 'aged, 80 and over', 'middle aged', 'young adult', 'adolescent', 'child', 'child, preschool',
             'infant', 'infant, newborn', 'animals', 'pregnancy', 'mice', 'rats'}
def tag(r):
    mesh = ';'.join(m for m in str(r.get('mesh', '')).split(';') if norm(m).strip('*') not in CHECKTAGS)
    t = norm(' '.join([r['title'], r['title2'], r['abstract'], r['kw'], mesh]))
    t = PHYS_STRESS.sub(' ', t)
    return [k for k, rx in TOPX.items() if rx.search(t)], [k for k, rx in POPX.items() if rx.search(t)]
