"""Step 6. Co-authorship network of authors with at least 5 included records (Figure 4 and its tables).

- Author names normalised to surname + first given name; an initial is merged with a full given name when only one matches.
- Authors with >= 5 records in any author position (272); an edge joins two authors who co-signed at least one record,
  weighted by the number of shared records (2,730 edges).
- Communities by Louvain modularity (networkx). The first figure used seed 1 on the graph as built; the first/last-author
  figure uses nodes and edges in sorted order with seed 2 (seeds 2-5 give the same partition), which is reproducible.
- First/last authorship follows the author order given by each source; single-author records count once.
Outputs: results/figures/pathology_coauthorship_network_min5.png, ..._min5_firstlast.png and the author and edge tables.
"""
import unicodedata, re, itertools, collections
import numpy as np, pandas as pd, networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from config import PROC, FIG, TAB
from style import apply_figure_style

d = pd.read_excel(PROC / 'Pathology_Amazon_Guianas_screened_classified.xlsx')


def _asc(s): return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
def asc(s): return _asc(s.replace('‐', '-').replace('–', '-'))


SUF = {'junior', 'jr', 'filho', 'neto', 'sobrinho', 'segundo'}


def parse(a):
    a = asc(a.strip())
    if ',' in a:
        sur, giv = a.split(',', 1); sur = sur.split(); giv = giv.replace('.', ' ').split()
    else:
        t = a.replace('.', ' ').split()
        if len(t) < 2: return None
        if t[-1].lower().strip(',') in SUF and len(t) > 2: sur = t[-2:]; giv = t[:-2]
        else: sur = t[-1:]; giv = t[:-1]
    if giv and giv[-1].lower() in SUF: sur = sur + [giv[-1]]; giv = giv[:-1]
    if not giv: return None
    s = re.sub(r'[^a-z\- ]', '', ' '.join(sur).lower()).strip()
    s = ' '.join(w for w in s.split() if w not in SUF) or s
    g = re.sub(r'[^a-z\-]', '', giv[0].lower())
    if not s or not g: return None
    if len(g) == 2 and giv[0].isupper(): g = g[0]
    return s, g


def build(d):
    recs = []; disp = collections.defaultdict(collections.Counter)
    for _, r in d.iterrows():
        l = []
        if pd.notna(r.authors):
            for a in str(r.authors).split(';'):
                pa = parse(a)
                if pa: l.append(pa); disp[pa][a.strip()] += 1
        recs.append(l)
    full = collections.defaultdict(set)
    for l in recs:
        for s, g in l:
            if len(g) > 1: full[(s, g[0])].add(g)

    def canon(pa):
        s, g = pa
        if len(g) == 1 and len(full[(s, g)]) == 1: return (s, next(iter(full[(s, g)])))
        return pa
    ordered = [[canon(x) for x in l] for l in recs]
    arts = [sorted(set(l)) for l in ordered]
    D2 = collections.defaultdict(collections.Counter)
    for pa, c in disp.items(): D2[canon(pa)].update(c)
    return ordered, arts, D2


ordered, arts, D2 = build(d)
cnt = collections.Counter(k for l in arts for k in l)
lead = collections.Counter()
for l in ordered:
    if not l: continue
    for k in {l[0]} | ({l[-1]} if len(l) > 1 else set()): lead[k] += 1


def nice(k):
    s, g = k; best = None
    for o, _ in D2[k].most_common():
        oo = o.replace('‐', '-')
        if ',' in oo: sur = oo.split(',')[0].strip()
        else:
            t = oo.replace('.', ' ').split(); sur = ' '.join(t[-2:]) if t[-1].lower() in SUF else t[-1]
        if _asc(sur).lower().replace(' ', '')[:4] == s.replace(' ', '')[:4] and not sur.isupper(): best = sur; break
    if best is None: best = ' '.join(w.capitalize() for w in s.split())
    return f"{g[0].upper()}. {best}".replace('Sílveira', 'Silveira')


keep = {k for k, v in cnt.items() if v >= 5}
G = nx.Graph()
for k in keep: G.add_node(k, n=cnt[k])
for l in arts:
    l = [k for k in l if k in keep]
    for a, b in itertools.combinations(l, 2):
        G.add_edge(a, b, weight=G[a][b]['weight'] + 1 if G.has_edge(a, b) else 1)
print('authors >=5 records:', G.number_of_nodes(), 'edges:', G.number_of_edges())

COL = ['#0072B2', '#E69F00', '#009E73', '#CC79A7', '#D55E00', '#56B4E9', '#8C6D31', '#7F3C8D']
BYTOP = {'H. Pontes': 'Cancers, Pará–Amazonas', 'R. Burbano': 'Cancers & leishmaniasis, Pará–Maranhão', 'L. Ferreira': 'Infections, Amazonas (Manaus)',
         'J. Quaresma': 'Infections & organ pathology, Pará', 'K. Alsibai': 'French Guiana', 'J. Pinheiro': 'Cancers, Pará',
         'C. Corbett': 'Leishmaniasis & skin infections, Pará', 'T. Pinheiro': 'Cancers, Amazonas'}


def draw(G, comm, size_lead, fname, title):
    cid = {k: i for i, c in enumerate(comm) for k in c}
    desc = [BYTOP.get(nice(max(c, key=lambda k: cnt[k])), f'Group {i + 1}') for i, c in enumerate(comm[:8])]
    H = G.subgraph([k for k in G if cid[k] < 8]).copy()
    pos = nx.spring_layout(H, weight='weight', seed=7, k=0.6, iterations=400)
    ctr = np.array(list(pos.values())).mean(0)
    lab = []
    for i in range(8):
        lab += sorted(comm[i], key=lambda k: (-lead[k], -cnt[k]) if size_lead else -cnt[k])[: (2 if i < 4 else 1)]
    if ('nacher', 'mathieu') in H and ('nacher', 'mathieu') not in lab: lab.append(('nacher', 'mathieu'))
    apply_figure_style(sizes=(9, 8, 7))
    fig, ax = plt.subplots(figsize=(7.2, 6.4))
    for a, b in H.edges:
        wi = H[a][b]['weight']; same = cid[a] == cid[b]
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=COL[cid[a]] if same else '#9AA5A0', lw=0.25 + 0.25 * min(wi, 8),
                alpha=min(0.08 + 0.04 * wi, 0.45) if size_lead else min(0.10 + 0.05 * wi, 0.55), zorder=1)
    S = lambda n: 4 + n * 2.2
    for k in H:
        if size_lead:
            ax.scatter(*pos[k], s=S(cnt[k]), facecolor='white', edgecolor=COL[cid[k]], linewidth=0.6, zorder=3)
            if lead[k] > 0: ax.scatter(*pos[k], s=S(lead[k]), color=COL[cid[k]], linewidth=0, zorder=4)
        else:
            ax.scatter(*pos[k], s=6 + cnt[k] * 2.2, color=COL[cid[k]], edgecolor='white', linewidth=0.4, zorder=3)
    used = []
    for k in sorted(lab, key=lambda k: pos[k][1]):
        v = np.array(pos[k]) - ctr; v = v / (np.linalg.norm(v) + 1e-9)
        tgt = np.array(pos[k]) + v * 0.3; moved = True
        while moved:
            moved = False
            for u, side in used:
                if abs(tgt[1] - u[1]) < 0.075 and np.sign(v[0]) == side and abs(tgt[0] - u[0]) < 0.6:
                    tgt = tgt + np.array([0, 0.08]); moved = True
        used.append((tgt, np.sign(v[0])))
        txt = f"{nice(k)} ({lead[k]}/{cnt[k]})" if size_lead else f"{nice(k)} ({cnt[k]})"
        ax.annotate(txt, pos[k], xytext=tgt, textcoords='data', fontsize=7, zorder=5, ha='left' if v[0] >= 0 else 'right', va='center',
                    arrowprops=dict(arrowstyle='-', color='#4A5568', lw=0.5, shrinkA=0, shrinkB=2))
    ax.set_axis_off(); ax.margins(0.12)
    hs = [Line2D([], [], marker='o', ls='', color=COL[i], markersize=6, label=f"{desc[i]} (n={len(comm[i])})") for i in range(8)]
    if size_lead:
        hs += [Line2D([], [], marker='o', ls='', markerfacecolor='#6B7A73', markeredgecolor='#6B7A73', markersize=7, label='Filled: first or last author'),
               Line2D([], [], marker='o', ls='', markerfacecolor='white', markeredgecolor='#6B7A73', markersize=9, label='Ring: all records')]
    ax.legend(handles=hs, loc='upper left', bbox_to_anchor=(0, 0.0), ncol=2, fontsize=7, handletextpad=0.3, columnspacing=1)
    ax.set_title(title, loc='left', fontsize=9)
    fig.savefig(FIG / fname); plt.close(fig)
    return cid, desc


# Figure with node size = all records (seed 1, graph as built)
comm1 = sorted(nx.community.louvain_communities(G, weight='weight', seed=1, resolution=1.0), key=len, reverse=True)
cid1, desc1 = draw(G, comm1, False, 'pathology_coauthorship_network_min5.png',
                   'Co-authorship among authors with ≥5 pathology records, Amazon and the Guianas')
pd.DataFrame([dict(author=nice(k), records=cnt[k], community=desc1[cid1[k]] if cid1[k] < 8 else 'other', degree=G.degree(k)) for k in G]
             ).sort_values('records', ascending=False).to_csv(TAB / 'pathology_coauthorship_authors_min5.csv', index=False, encoding='utf-8-sig')
pd.DataFrame([dict(source=nice(a), target=nice(b), shared_records=G[a][b]['weight']) for a, b in G.edges]
             ).sort_values('shared_records', ascending=False).to_csv(TAB / 'pathology_coauthorship_edges_min5.csv', index=False, encoding='utf-8-sig')

# Figure with filled disc = first/last-author records (reproducible partition: sorted graph, seed 2)
G2 = nx.Graph(); G2.add_nodes_from(sorted(G.nodes))
G2.add_weighted_edges_from(sorted((min(a, b), max(a, b), G[a][b]['weight']) for a, b in G.edges))
comm2 = sorted(nx.community.louvain_communities(G2, weight='weight', seed=2), key=len, reverse=True)
cid2, desc2 = draw(G2, comm2, True, 'pathology_coauthorship_network_min5_firstlast.png',
                   'Who leads: first- or last-author records among authors with ≥5 pathology records')
pd.DataFrame([dict(author=nice(k), records_all=cnt[k], records_first_or_last=lead[k], share_first_or_last=round(lead[k] / cnt[k] * 100),
                   community=desc2[cid2[k]] if cid2[k] < 8 else 'other') for k in G2]
             ).sort_values(['records_first_or_last', 'records_all'], ascending=False).to_csv(TAB / 'pathology_coauthorship_authors_min5_firstlast.csv', index=False, encoding='utf-8-sig')
print('communities (seed 2):', [len(c) for c in comm2[:8]], desc2)
