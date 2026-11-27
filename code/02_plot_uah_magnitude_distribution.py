import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde
from plot_utils import parser, city_table, geometry, numeric, map_axis, points, panel, clean, save


def main():
    p = parser(True)
    p.add_argument('--kde-bandwidth', type=float, default=None)
    a = p.parse_args()
    d = numeric(city_table(a.cities, ['UAH_mean'], coordinates=a.coordinates, spatial=not a.statistics_only), ['UAH_mean'])
    fn = d[d.category == 'FN']
    v = d.UAH_mean.to_numpy(); f = fn.UAH_mean.to_numpy()
    if len(f) < 2 or np.std(f) == 0 or np.std(v) == 0:
        raise ValueError('KDE requires variable samples')
    p75 = np.quantile(v, .75)
    if not 1 < p75 < 1.5:
        raise ValueError('Expected global P75 between 1 and 1.5 °C')
    fig = plt.figure(figsize=(10, 4 if a.statistics_only else 8))
    gs = fig.add_gridspec(1, 2, wspace=.35) if a.statistics_only else fig.add_gridspec(2, 2, height_ratios=[1, 1], hspace=.43, wspace=.35)
    if not a.statistics_only:
        if a.world is None: raise ValueError('--world is required for maps')
        ax = fig.add_subplot(gs[0, :]); map_axis(ax, geometry(a.world))
        points(ax, d[d.category != 'FN'], 'Non-FN cities', '#A6A6A6')
        points(ax, fn[fn.UAH_mean <= 1], 'Low-magnitude FN (≤1 °C)', '#F0AB85')
        points(ax, fn[fn.UAH_mean > 1], 'High-magnitude FN (>1 °C)', '#B72F25', zorder=4)
        ax.legend(ncol=3, loc='upper center', bbox_to_anchor=(.5, -.13), frameon=False, markerscale=2.5, fontsize=8)
        panel(ax, 'A', -.025)
    b = fig.add_subplot(gs[-1, 0]); clean(b)
    low, high = min(v.min(), 0), max(v.max(), 3)
    grid = np.linspace(low - .1, high + .1, 800)
    for values, name, color in [(v, 'All cities', '#999999'), (f, 'FN cities', '#D28C39')]:
        q25, med, q75 = np.quantile(values, [.25,.5,.75])
        b.axvspan(q25, q75, color=color, alpha=.12)
        b.axvline(med, color=color, linewidth=1.3)
        b.plot(grid, gaussian_kde(values, bw_method=a.kde_bandwidth)(grid), color=color, label='%s (N=%s)' % (name, format(len(values), ',')))
    b.set(xlabel='Long-term mean UAH (°C)', ylabel='Kernel density', ylim=(0, None)); b.legend(frameon=False, fontsize=8); panel(b,'B')
    c = fig.add_subplot(gs[-1, 1]); clean(c)
    bins = [-np.inf, .5, 1, p75, 1.5, np.inf]
    labels = ['≤0.5', '0.5–1.0', '1.0–P75', 'P75–1.5', '>1.5']
    counts = pd.cut(f, bins=bins, labels=labels, right=True).value_counts().reindex(labels).to_numpy()
    shares = counts / len(f) * 100
    c.bar(np.arange(5), shares, color=['#F1C49A','#E6A47E','#D78064','#C95D47','#B72F25'], width=.72)
    for i, (n, share) in enumerate(zip(counts, shares)):
        c.text(i, share + 1, '%s\n(%.1f%%)' % (format(int(n), ','), share), ha='center', fontsize=8)
    c.set_xticks(np.arange(5)); c.set_xticklabels(labels, rotation=20, ha='right')
    c.set(ylabel='Share of FN cities (%)', ylim=(0, max(shares)*1.30 + 1)); panel(c,'C')
    c.text(.98,.98,'P75 (all) = %.3f °C' % p75, transform=c.transAxes, ha='right', va='top', fontsize=8)
    save(fig, a.out, 'Figure_2_BC' if a.statistics_only else 'Figure_2')


if __name__ == '__main__':
    main()
