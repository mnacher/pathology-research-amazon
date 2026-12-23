"""Step 4. Figure 1 (timeline and theme shares) and Figure 2 (map with theme pies), with their tables.
Needs data/geo/ne_10m_admin_1_states_provinces.geojson and ne_50m_admin_0_countries.geojson (Natural Earth, public domain; see README).
"""
from config import WORK, FIG, TAB, GEO as GEOD
from style import apply_figure_style, panel_letter
TITLE_A = 'Pathology research rose from about 6 records a year in the 1990s to over 120 a year since 2020'
TITLE_B = 'Other cancers rose to 38% of records; leishmaniasis, leprosy and skin mycoses fell to 6%'
TITLE_M = 'Pará and Amazonas lead pathology research; French Guiana ranks fourth, after Maranhão'
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
apply_figure_style(sizes=(9, 8, 7))
import sys, re, textwrap, numpy as np, pandas as pd
from matplotlib.patches import Wedge, Circle, Patch
import sys, re, textwrap, numpy as np, pandas as pd
from matplotlib.patches import Wedge, Circle, Patch
d = pd.read_pickle(WORK / 'included.pkl')
ORDER = ['Cervical cytology & HPV', 'Gastric cancer & H. pylori', 'Other cancers', 'Leishmaniasis, leprosy & skin mycoses', 'Other infections',
         'Forensic & autopsy pathology', 'Molecular & diagnostic methods', 'Non-neoplastic organ pathology', 'Other']
COL = dict(zip(ORDER, ['#CC79A7', '#8B5A2B', '#E69F00', '#009E73', '#D55E00', '#000000', '#0072B2', '#56B4E9', '#BBBBBB']))
MIL = [(1934, 'Yellow Fever Service viscerotomies: visceral leishmaniasis found in liver fragments'), (1936, 'Institute of Experimental Pathology of the North founded in Belém (later Instituto Evandro Chagas)'),
       (1998, 'Viva Mulher: national cervical cytology screening programme (Brazil)'), (2020, 'COVID-19 pandemic'),
       (2024, 'HPV DNA test incorporated into the Brazilian public health system (SUS)'), (2025, 'University hospital (CHU) of French Guiana created; new HPV-based screening guidelines in Brazil')]
yrs = np.arange(1970, 2027)
bins = [0, 1990, 2000, 2010, 2020, 2027]; plab = ['before 1990', '1990–99', '2000–09', '2010–19', '2020–26']
d['per'] = pd.cut(d.yr, bins, right=False, labels=plab)
share = pd.crosstab(d.per, d.group, normalize='index').reindex(columns=ORDER).fillna(0) * 100
nper = d.per.value_counts().reindex(plab)
apply_figure_style(sizes=(9, 8, 7))
# Methods: pathology_timeline_themes.png
# 1. Records from OpenAlex, PubMed, LILACS and SciELO (searched 2 Dec 2026; duplicates removed by PMID, DOI and title) on pathology in the Amazon and the Guianas (pathology topic with a regional place or author, or a regional pathology-department author), screened by keyword rules; veterinary, laboratory-animal and plant studies excluded.
# 2. Each record was given one main theme: the theme whose keywords (English, Portuguese, Spanish, French) occur most often in its title (counted twice) and abstract; 11 themes were merged into 9 groups.
# 3. Panel a: records per publication year, 1970-2026 (2026 incomplete; earlier years not shown), stacked by main theme; numbered lines mark milestones, the 1930s ones as an arrow at the left edge.
# 4. Panel b: share of each period's records by main theme (all years).
fig = plt.figure(figsize=(6.9, 6.4))
gs = fig.add_gridspec(3, 1, height_ratios=[1.35, 1, 0.13], hspace=0.9)
ax = fig.add_subplot(gs[0])
bottom = np.zeros(len(yrs))
for g in ORDER:
    c = d[d.group == g].yr.value_counts().reindex(yrs, fill_value=0).values
    ax.bar(yrs, c, bottom=bottom, color=COL[g], width=0.85, label=g, linewidth=0); bottom += c
top = bottom.max()
for i, (y, lab) in enumerate(MIL, 1):
    if y < 1970:
        ax.text(1970.2 + (i - 1) * 2.2, top * 1.08, str(i), ha='center', va='center', fontsize=7, color='white', fontweight='bold', bbox=dict(boxstyle='circle,pad=0.2', fc='0.35', ec='none'))
        continue
    ax.axvline(y, color='0.35', lw=0.6, ls=':', zorder=0)
    ax.text(y + (0.0 if y != 2025 else 0.9) - (0.9 if y == 2024 else 0), top * 1.08, str(i), ha='center', va='center', fontsize=7, color='white', fontweight='bold', bbox=dict(boxstyle='circle,pad=0.2', fc='0.35', ec='none'))
ax.annotate('', xy=(1969.4, top * 1.08), xytext=(1972.0 + 2.2, top * 1.08), arrowprops=dict(arrowstyle='->', color='0.35', lw=0.7))
ax.set_ylim(0, top * 1.16); ax.set_xlim(1969.3, 2026.7); ax.set_ylabel('Records per year')
ax.set_title(TITLE_A, loc='left')
ax.legend(ncol=3, loc='upper left', bbox_to_anchor=(-0.02, -0.13), fontsize=7, handlelength=1, columnspacing=0.8, frameon=False)
panel_letter(ax, 'a')
ax2 = fig.add_subplot(gs[1]); left = np.zeros(len(plab))
for g in ORDER:
    v = share[g].values
    ax2.barh(range(len(plab)), v, left=left, color=COL[g], height=0.72, linewidth=0)
    for j, (l, w) in enumerate(zip(left, v)):
        if w >= 7: ax2.text(l + w / 2, j, f'{w:.0f}', ha='center', va='center', fontsize=7,
                            color='white' if g in ('Gastric cancer & H. pylori', 'Other infections', 'Forensic & autopsy pathology', 'Molecular & diagnostic methods', 'Leishmaniasis, leprosy & skin mycoses') else '#222')
    left += v
ax2.set_yticks(range(len(plab))); ax2.set_yticklabels([f'{p} (n = {nper[p]:,})' for p in plab])
ax2.invert_yaxis(); ax2.set_xlim(0, 100); ax2.set_xlabel('Share of records in the period (%)')
ax2.set_title(TITLE_B, loc='left')
panel_letter(ax2, 'b')
ax3 = fig.add_subplot(gs[2]); ax3.axis('off')
ax3.text(0, 1, '\n'.join(textwrap.wrap('Milestones: ' + '   '.join(f'{i} {y}: {lab}' for i, (y, lab) in enumerate(MIL, 1)), 118)), fontsize=7, va='top', color='0.25', transform=ax3.transAxes)
fig.savefig(FIG / 'pathology_timeline_themes.png')
plt.close(fig)
import geopandas as gpd
from matplotlib.patches import Wedge, Circle
apply_figure_style(sizes=(9, 8, 7))
GEO = str(GEOD) + '/'
a1 = gpd.read_file(GEO + 'ne_10m_admin_1_states_provinces.geojson'); a0 = gpd.read_file(GEO + 'ne_50m_admin_0_countries.geojson')
ST = {'BR:Amazonas': 'Amazonas', 'BR:Para': 'Pará', 'BR:Acre': 'Acre', 'BR:Amapa': 'Amapá', 'BR:Rondonia': 'Rondônia', 'BR:Roraima': 'Roraima',
      'BR:Mato Grosso': 'Mato Grosso', 'BR:Maranhao': 'Maranhão', 'BR:Tocantins': 'Tocantins'}
geoms = {k: a1[(a1.adm0_a3 == 'BRA') & (a1.name == v)].geometry.union_all() for k, v in ST.items()}
geoms['GF'] = a1[a1.name == 'Guyane française'].geometry.union_all()
for k, iso in {'GY': 'GUY', 'SR': 'SUR', 'PE': 'PER', 'CO': 'COL', 'EC': 'ECU', 'BO': 'BOL', 'VE': 'VEN'}.items():
    geoms[k] = a0[a0.ADM0_A3 == iso].geometry.union_all()
LAB = {**ST, 'GF': 'French Guiana', 'GY': 'Guyana', 'SR': 'Suriname', 'PE': 'Peru', 'CO': 'Colombia', 'EC': 'Ecuador', 'BO': 'Bolivia', 'VE': 'Venezuela'}
rows = []
for k in geoms:
    g = d[d.terr2.map(lambda x: k in x.split(';'))]
    rows.append(dict(terr=k, n=len(g), **{c: (g.group == c).sum() for c in ORDER}))
T = pd.DataFrame(rows).set_index('terr')
# pie centres: territory interior, or offset with a leader where territories are small or crowded
CEN = {k: (geoms[k].representative_point().x, geoms[k].representative_point().y) for k in geoms}
CEN.update({'PE': (-75.0, -8.5), 'CO': (-73.0, 3.0), 'VE': (-65.0, 6.5), 'BO': (-64.5, -15.5), 'EC': (-78.0, -1.5), 'BR:Para': (-52.0, -4.0),
            'BR:Amazonas': (-64.0, -4.0), 'BR:Maranhao': (-45.3, -5.2), 'BR:Mato Grosso': (-55.5, -13.0), 'BR:Tocantins': (-48.3, -10.3)})
OFF = {'GY': (-58.5, 9.6), 'SR': (-55.0, 9.6), 'GF': (-51.6, 9.6), 'BR:Amapa': (-47.6, 2.8), 'BR:Acre': (-71.5, -11.3), 'BR:Rondonia': (-62.0, -10.6)}
RMAX, NMAX = 2.7, T.n.max()
rad = lambda n: max(0.42, RMAX * np.sqrt(n / NMAX))


apply_figure_style(sizes=(9, 8, 7))
OFF = {'GY': (-60.5, 10.6), 'SR': (-56.0, 10.6), 'GF': (-51.3, 10.6), 'BR:Amapa': (-47.4, 3.0), 'BR:Acre': (-71.5, -11.3), 'BR:Rondonia': (-62.0, -10.6)}
LABEL_ABOVE = {'GY', 'SR', 'GF'}
X0, X1, Y0, Y1 = -82.0, -42.0, -19.0, 13.6
# Methods: pathology_map_pies.png
apply_figure_style(sizes=(9, 8, 7))
# Methods: pathology_map_pies.png
# 1. Same screened pathology records (OpenAlex, PubMed, LILACS and SciELO) as the timeline; each record counted in every territory named in its title or abstract, or, if none, in the territory of a regional author's affiliation (131 records with neither are not mapped).
# 2. Pie area is proportional to the number of records naming the territory; slices are the share of each main theme (one main theme per record, from keyword counts).
# 3. Brazilian states are mapped individually; Peru, Colombia, Ecuador, Bolivia and Venezuela are shaded as whole countries but counts come from Amazonian place names only.
fig = plt.figure(figsize=(7.2, 6.6))
ax = fig.add_axes([0.0, 0.17, 1.0, 0.79])
a0.plot(ax=ax, color='#efeeea', edgecolor='white', lw=0.5)
gpd.GeoSeries(list(geoms.values()), crs=4326).plot(ax=ax, color='#dde3ea', edgecolor='white', lw=0.6)
for k, r in T.sort_values('n', ascending=False).iterrows():
    x, y = OFF.get(k, CEN[k]); R = rad(r.n)
    if k in OFF:
        cx, cy = CEN[k]; dx, dy = x - cx, y - cy; L = np.hypot(dx, dy)
        ax.plot([cx, x - dx / L * R], [cy, y - dy / L * R], color='0.45', lw=0.6, zorder=3)
    start = 90
    for c in ORDER:
        frac = r[c] / r.n
        if frac <= 0: continue
        ax.add_patch(Wedge((x, y), R, start - 360 * frac, start, facecolor=COL[c], edgecolor='white', lw=0.35, zorder=4)); start -= 360 * frac
    ax.add_patch(Circle((x, y), R, fill=False, ec='0.3', lw=0.5, zorder=5))
    if k in LABEL_ABOVE:
        ax.text(x, y + R + 0.25, f'{LAB[k]}\n{r.n:,}', ha='center', va='bottom', fontsize=7, zorder=6, linespacing=1.0)
    else:
        ax.text(x, y - R - 0.25, f'{LAB[k]}\n{r.n:,}', ha='center', va='top', fontsize=7, zorder=6, linespacing=1.0, bbox=dict(fc='white', ec='none', alpha=0.75, pad=0.3))
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal'); ax.axis('off')
ax.set_title(TITLE_M, loc='left')
for n, xx in zip([25, 100, 400], [-81.0, -79.0, -75.6]):
    ax.add_patch(Circle((xx, -18.2 + rad(n)), rad(n), fill=False, ec='0.3', lw=0.6))
    ax.text(xx, -18.5, f'{n:,}', ha='center', va='top', fontsize=7)
ax.text(-81.8, -18.2 + 2 * rad(400) + 0.4, 'Records (pie area)', ha='left', fontsize=7)
fig.legend(handles=[Patch(fc=COL[c], label=c) for c in ORDER], loc='upper left', bbox_to_anchor=(0.02, 0.165), ncol=3, fontsize=7,
           frameon=False, handlelength=1, columnspacing=0.8, title='Main theme', title_fontsize=7, alignment='left')
fig.text(0.02, 0.0, 'Peru, Colombia, Ecuador, Bolivia and Venezuela: counts are records naming their Amazonian regions; whole countries are shaded.', fontsize=7, color='0.3')
fig.savefig(FIG / 'pathology_map_pies.png')
T.rename(index=LAB)[['n'] + ORDER].sort_values('n', ascending=False).rename(columns={'n': 'records'}).to_csv(TAB / 'pathology_territory_by_theme.csv')
pd.crosstab(d.per, d.group).reindex(columns=ORDER).assign(total=lambda x: x.sum(1)).to_csv(TAB / 'pathology_period_by_theme.csv')
print('saved width in:', round(Image.open(FIG / 'pathology_map_pies.png').size[0] / 400, 2))
plt.close(fig)
