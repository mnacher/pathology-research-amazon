"""Step 7. Geographical fragmentation of the co-authorship network (Figure 5 and metrics table).

Each author with >= 5 records is assigned to the territory where most of their records' study sites lie
(records naming several territories split equally); the database has no consistent author affiliations,
so study-site territory is a proxy for where authors are based.
Metrics: within-territory and within-country share of link weight against 2,000 label permutations (seed 42),
attribute assortativity, modularity of the territory partition and of the Louvain partition, NMI between them,
and for each main territory the share of link weight leaving it against 500 permutations.
"""
import importlib.util, collections, itertools
import numpy as np, pandas as pd, networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from networkx.algorithms import community as nxc
from sklearn.metrics import normalized_mutual_info_score as nmi
from config import PROC, FIG, TAB
from style import apply_figure_style

spec = importlib.util.spec_from_file_location('net', __file__.replace('07_network_fragmentation.py', '06_coauthorship_network.py'))
d = pd.read_excel(PROC / 'Pathology_Amazon_Guianas_screened_classified.xlsx')
# reuse the name normalisation of step 6 without redrawing its figures
src = open(spec.origin, encoding='utf-8').read().split("ordered, arts, D2 = build(d)")[0]
ns = {}; exec(src.replace("d = pd.read_excel(PROC / 'Pathology_Amazon_Guianas_screened_classified.xlsx')", ''), ns)
ordered, arts, _ = ns['build'](d)
cnt = collections.Counter(k for l in arts for k in l)
keep = {k for k, v in cnt.items() if v >= 5}
G = nx.Graph(); G.add_nodes_from(sorted(keep))
E = collections.Counter()
for l in arts:
    l = [k for k in l if k in keep]
    for a, b in itertools.combinations(sorted(l), 2): E[(a, b)] += 1
G.add_weighted_edges_from(sorted((a, b, w) for (a, b), w in E.items()))
print(G.number_of_nodes(), G.number_of_edges())

d['terrs'] = d.territories.fillna('').str.split(r'\s*[;,|]\s*').apply(lambda l: [t for t in l if t])
at = collections.defaultdict(collections.Counter)
for l, ts in zip(arts, d.terrs):
    for k in l:
        if k in keep:
            for t in ts: at[k][t] += 1 / len(ts)
T = {k: (at[k].most_common(1)[0][0] if at[k] else 'Unknown') for k in G}


def grp(t):
    if t.startswith('BR:'): return t.split(':')[1].replace('Para', 'Pará').replace('Maranhao', 'Maranhão').replace('Amapa', 'Amapá').replace('Rondonia', 'Rondônia')
    return {'GF': 'French Guiana', 'SR': 'Suriname', 'GY': 'Guyana', 'PE': 'Peru', 'CO': 'Colombia', 'VE': 'Venezuela', 'EC': 'Ecuador', 'BO': 'Bolivia'}.get(t, t)


TT = {k: grp(v) for k, v in T.items()}
C = {k: ('Brazil' if T[k].startswith('BR:') else grp(T[k])) for k in G}
nx.set_node_attributes(G, TT, 'terr'); nx.set_node_attributes(G, C, 'country')
W = sum(w for *_, w in G.edges(data='weight'))
def within(lbl): return sum(w for a, b, w in G.edges(data='weight') if lbl[a] == lbl[b]) / W
rng = np.random.default_rng(42); nodes = list(G)


def perm(lbl, n=2000):
    vals = np.array([lbl[k] for k in nodes])
    return np.array([within(dict(zip(nodes, rng.permutation(vals)))) for _ in range(n)])


res = {}
for name, lbl in [('territory', TT), ('country', C)]:
    obs = within(lbl); null = perm(lbl)
    groups = collections.defaultdict(set)
    for k, v in lbl.items(): groups[v].add(k)
    res[name] = dict(within_obs=obs, null_mean=null.mean(), null_sd=null.std(), z=(obs - null.mean()) / null.std(),
                     p=(np.sum(null >= obs) + 1) / (len(null) + 1), modularity=nxc.modularity(G, list(groups.values()), weight='weight'),
                     assortativity=nx.attribute_assortativity_coefficient(G, 'terr' if name == 'territory' else 'country'))
print(pd.DataFrame(res).round(3))
comm = sorted(nxc.louvain_communities(G, weight='weight', seed=2), key=len, reverse=True)
cid = {k: i for i, c in enumerate(comm) for k in c}
Qlouv = nxc.modularity(G, comm, weight='weight')
NMI = nmi([TT[k] for k in nodes], [cid[k] for k in nodes])
cross = [(a, b, w) for a, b, w in G.edges(data='weight') if C[a] != C[b]]
shared = sum(1 for l in arts if len({C[k] for k in l if k in keep}) > 1)
print('Louvain Q', round(Qlouv, 3), 'NMI', round(NMI, 3), 'cross-country edges', cross)

main = ['Pará', 'Amazonas', 'Maranhão', 'French Guiana']
lab = lambda k: TT[k] if TT[k] in main else 'Other'
M = pd.DataFrame(0.0, index=main + ['Other'], columns=main + ['Other'])
for a, b, w in G.edges(data='weight'):
    x, y = lab(a), lab(b); M.loc[x, y] += w
    if x != y: M.loc[y, x] += w
vals = np.array([TT[k] for k in nodes]); NUL = {t: [] for t in main}


def ext_share(lbl, t):
    ins = ext = 0
    for a, b, w in G.edges(data='weight'):
        ia, ib = lbl[a] == t, lbl[b] == t
        if ia and ib: ins += w
        elif ia or ib: ext += w
    return ext / (ins + ext) if ins + ext else np.nan


obs = {t: ext_share(TT, t) * 100 for t in main}
for _ in range(500):
    p = dict(zip(nodes, rng.permutation(vals)))
    for t in main: NUL[t].append(ext_share(p, t) * 100)
nul = {t: (np.mean(v), np.percentile(v, 2.5), np.percentile(v, 97.5)) for t, v in NUL.items()}
Mpct = (M.loc[main, main].T / M.loc[main].sum(1)).T * 100

apply_figure_style(sizes=(9, 8, 7))
lbls = ['Pará', 'Amazonas', 'Maranhão', 'Fr. Guiana']; y = np.arange(4)[::-1]
fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw={'width_ratios': [1.1, 1], 'wspace': 0.6})
a.imshow(np.log10(Mpct.values + 0.01), cmap='Greens', vmin=-1, vmax=2)
for i in range(4):
    for j in range(4):
        v = Mpct.values[i, j]; a.text(j, i, f"{v:.1f}" if v < 10 else f"{v:.0f}", ha='center', va='center', fontsize=7, color='white' if v > 30 else '#14302A')
a.set_xticks(range(4)); a.set_xticklabels(lbls, rotation=35, ha='right'); a.set_yticks(range(4)); a.set_yticklabels(lbls)
a.set_xlabel('Linked to'); a.set_ylabel('Authors based in'); a.set_title('Share of co-authorship links (%)', loc='left', fontsize=9)
for s in a.spines.values(): s.set_visible(False)
a.tick_params(length=0)
b.barh(y, [obs[t] for t in main], color='#2F8F5B', height=0.6, label='Observed')
for yi, t in zip(y, main):
    m, lo, hi = nul[t]; b.plot([lo, hi], [yi, yi], color='#4A5568', lw=1.2); b.plot(m, yi, 'o', color='#4A5568', ms=4)
    b.text(obs[t] + 1.5, yi - 0.32, f"{obs[t]:.1f}", fontsize=7, va='center', color='#14302A')
b.set_yticks(y); b.set_yticklabels(lbls); b.set_xlim(0, 100); b.set_ylim(-0.5, 4.3); b.set_xlabel('Links leaving the territory (%)')
b.plot([], [], 'o-', color='#4A5568', ms=4, label='Random placement')
b.legend(loc='upper right', fontsize=7, handlelength=1.2, ncol=2, bbox_to_anchor=(1.02, 1.02))
b.set_title('External links vs. random expectation', loc='left', fontsize=9)
fig.savefig(FIG / 'pathology_network_geographic_fragmentation.png'); plt.close(fig)

rows = [dict(metric='Within-territory share of link weight (%)', observed=round(res['territory']['within_obs'] * 100, 1), random_mean=round(res['territory']['null_mean'] * 100, 1), z=round(res['territory']['z'], 1), p='<0.001'),
        dict(metric='Within-country share of link weight (%)', observed=round(res['country']['within_obs'] * 100, 2), random_mean=round(res['country']['null_mean'] * 100, 1), z=round(res['country']['z'], 1), p='<0.001'),
        dict(metric='Territory assortativity (r)', observed=round(res['territory']['assortativity'], 2)),
        dict(metric='Country assortativity (r)', observed=round(res['country']['assortativity'], 2)),
        dict(metric='Modularity of territory partition (Q)', observed=round(res['territory']['modularity'], 2)),
        dict(metric='Modularity of Louvain partition (Q)', observed=round(Qlouv, 2)),
        dict(metric='NMI Louvain communities vs territory', observed=round(NMI, 2)),
        dict(metric='Links between French Guiana and Brazil (edges / shared records)', observed=f"{len(cross)} / {shared}")]
for t in main: rows.append(dict(metric=f'External link share, {t} (%)', observed=round(obs[t], 1), random_mean=round(nul[t][0], 1)))
pd.DataFrame(rows).to_csv(TAB / 'pathology_network_fragmentation_metrics.csv', index=False, encoding='utf-8-sig')
