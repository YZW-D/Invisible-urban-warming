import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from plot_utils import parser, city_table, geometry, map_axis, points, panel, save, COLORS


def main():
    a = parser(True).parse_args()
    d = city_table(a.cities, coordinates=a.coordinates, spatial=not a.statistics_only)
    counts = d.category.value_counts().reindex(['TP', 'FN', 'FP', 'TN'], fill_value=0)
    n = len(d)
    fig = plt.figure(figsize=(10, 4 if a.statistics_only else 8))
    gs = fig.add_gridspec(1, 2, wspace=.25) if a.statistics_only else fig.add_gridspec(2, 2, height_ratios=[1.05, 1], hspace=.45, wspace=.25)
    if not a.statistics_only:
        if a.world is None: raise ValueError('--world is required for maps')
        world = geometry(a.world)
        ax = fig.add_subplot(gs[0, :])
        map_axis(ax, world)
        for cat in ['TN', 'FP', 'FN', 'TP']:
            points(ax, d[d.category == cat], cat, COLORS[cat])
        handles, labels = ax.get_legend_handles_labels()
        order = [labels.index(k) for k in ['TP', 'FN', 'TN', 'FP']]
        ax.legend([handles[i] for i in order], [labels[i] for i in order], ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.13), frameon=False, markerscale=2.5)
        panel(ax, 'A', -0.025)
    b = fig.add_subplot(gs[-1, 0])
    for x, y, k in [(0, 1, 'TP'), (1, 1, 'FN'), (0, 0, 'FP'), (1, 0, 'TN')]:
        b.add_patch(Rectangle((x + .025, y + .025), .95, .95, facecolor='white', edgecolor=COLORS[k], linewidth=1.6))
        b.text(x + .5, y + .5, '%s\n%s cities' % (k, format(int(counts[k]), ',')), ha='center', va='center', fontsize=11)
    b.set(xlim=(0, 2), ylim=(0, 2), aspect='equal')
    b.set_xticks([.5, 1.5]); b.set_xticklabels(['OUH ↑', 'OUH not ↑'])
    b.set_yticks([.5, 1.5]); b.set_yticklabels(['UAH not ↑', 'UAH ↑'])
    b.tick_params(length=0)
    for s in b.spines.values(): s.set_visible(False)
    panel(b, 'B', -0.22)
    c = fig.add_subplot(gs[-1, 1])
    order = ['TP', 'TN', 'FP', 'FN']
    c.pie(counts[order], colors=[COLORS[k] for k in order], startangle=150, counterclock=False, wedgeprops={'width': .40, 'edgecolor': 'white'}, labels=['%s: %s (%.1f%%)' % (k, format(int(counts[k]), ','), 100*counts[k]/n) for k in order], labeldistance=1.06, textprops={'fontsize':8})
    fn = counts.FN / (counts.TP + counts.FN) if counts.TP + counts.FN else np.nan
    fp = counts.FP / (counts.TP + counts.FP) if counts.TP + counts.FP else np.nan
    c.text(.5, -.09, 'FN / UAH ↑ = %.1f%%\nFP / OUH ↑ = %.1f%%' % (100*fn, 100*fp), transform=c.transAxes, ha='center', va='top')
    panel(c, 'C')
    save(fig, a.out, 'Figure_1_BC' if a.statistics_only else 'Figure_1')


if __name__ == '__main__':
    main()
