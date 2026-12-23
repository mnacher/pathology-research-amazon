"""Step 5. Figure 3: technology (TRL) and societal (SRL) readiness levels by period and by theme group."""
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from config import WORK, FIG
from style import apply_figure_style, panel_letter
d = pd.read_pickle(WORK / 'included.pkl')
plab = ['before 1990', '1990–99', '2000–09', '2010–19', '2020–26']
nper = d.per.value_counts().reindex(plab)
import matplotlib.colors as mcolors
BANDS = ['1', '2', '3–4', '5–6', '7–9']
TCOL = ['#deebf7', '#9ecae1', '#4292c6', '#2171b5', '#08306b']
SCOL = ['#fee6ce', '#fdae6b', '#f16913', '#d94801', '#7f2704']
tr = pd.crosstab(d.per, d.trlb, normalize='index').reindex(index=plab, columns=BANDS).fillna(0) * 100
sr = pd.crosstab(d.per, d.srlb, normalize='index').reindex(index=plab, columns=BANDS).fillna(0) * 100
gs_ = d.groupby('group').agg(n=('trl', 'size'), trl5=('trl', lambda s: (s >= 5).mean() * 100), srl3=('srl', lambda s: (s >= 3).mean() * 100))
gs2 = gs_.sort_values('srl3')


apply_figure_style(sizes=(9, 8, 7))
fig = plt.figure(figsize=(5.3, 6.5))
gsx = fig.add_gridspec(2, 2, height_ratios=[1, 1.45], hspace=0.78, wspace=0.08)
for k, (tab, cols, name, letter) in enumerate([(tr, TCOL, 'Technology (TRL)', 'a'), (sr, SCOL, 'Society (SRL)', 'b')]):
    ax = fig.add_subplot(gsx[0, k]); left = np.zeros(len(plab))
    for b, c in zip(BANDS, cols):
        v = tab[b].values; ax.barh(range(len(plab)), v, left=left, color=c, height=0.72, linewidth=0, label=b)
        for j, (l, w) in enumerate(zip(left, v)):
            if w >= 12: ax.text(l + w / 2, j, f'{w:.0f}', ha='center', va='center', fontsize=7, color='white' if b in ('3–4', '5–6', '7–9') else '#222')
        left += v
    ax.set_yticks(range(len(plab))); ax.invert_yaxis(); ax.set_xlim(0, 100)
    ax.set_yticklabels([f'{p} (n = {nper[p]:,})' for p in plab] if k == 0 else [])
    ax.set_xlabel('Share of records (%)'); ax.set_title(name, loc='left')
    ax.legend(ncol=5, loc='upper left', bbox_to_anchor=(-0.02, -0.3), fontsize=7, handlelength=0.8, columnspacing=0.4, handletextpad=0.3, frameon=False, title='Level', title_fontsize=7, alignment='left')
    panel_letter(ax, letter, dx=-0.62 if k == 0 else -0.13)
ax = fig.add_subplot(gsx[1, :])
y = np.arange(len(gs2))
ax.barh(y + 0.19, gs2.srl3, height=0.36, color=SCOL[2], label='SRL 3 or above')
ax.barh(y - 0.19, gs2.trl5, height=0.36, color=TCOL[3], label='TRL 5 or above')
for yy, (g, r) in zip(y, gs2.iterrows()):
    ax.text(r.srl3 + 0.8, yy + 0.19, f'{r.srl3:.0f}', va='center', fontsize=7); ax.text(r.trl5 + 0.8, yy - 0.19, f'{r.trl5:.0f}', va='center', fontsize=7)
ax.set_yticks(y); ax.set_yticklabels([f'{g} ({int(r.n)})' for g, r in gs2.iterrows()])
ax.set_xlim(0, 68); ax.set_xlabel('Share of records in the theme (%)')
ax.legend(loc='lower right', fontsize=7, frameon=False, handlelength=1)
ax.set_title('Cervical screening leads on societal readiness,\ndiagnostic methods on technology', loc='left')
panel_letter(ax, 'c', dx=-0.62)
fig.savefig(FIG / 'pathology_readiness_trl_srl.png')
plt.close(fig)
