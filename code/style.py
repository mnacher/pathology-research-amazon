"""Minimal figure style used for the published figures (stand-in for the authoring environment's helpers)."""
import matplotlib as mpl


def apply_figure_style(sizes=(9, 8, 7), **_):
    base, mid, small = sizes
    mpl.rcParams.update({'font.size': base, 'axes.titlesize': base, 'axes.labelsize': base, 'legend.fontsize': mid,
                         'xtick.labelsize': small, 'ytick.labelsize': small, 'axes.spines.top': False, 'axes.spines.right': False,
                         'xtick.direction': 'out', 'ytick.direction': 'out', 'legend.frameon': False, 'axes.titleweight': 'regular',
                         'axes.titlelocation': 'left', 'savefig.dpi': 400, 'savefig.bbox': 'tight', 'pdf.fonttype': 42, 'ps.fonttype': 42})


def panel_letter(ax, letter, dx=-0.18, dy=1.02, case='lower', fontsize=None):
    ax.text(dx, dy, letter.lower() if case == 'lower' else letter.upper(), transform=ax.transAxes, fontsize=fontsize or mpl.rcParams['font.size'] + 1,
            fontweight='bold', va='bottom', ha='left')


def render_check(*a, **k):
    return {}
