from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

COLORS = {'TP': '#A51F25', 'FN': '#DB9D22', 'FP': '#1982A1', 'TN': '#83A744'}
CATEGORIES = ('TP', 'FN', 'FP', 'TN')
DATA_DIR = Path(__file__).resolve().parent.parent / 'data'

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.linewidth': 0.8, 'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.facecolor': 'white'})


def parser(map_data=False):
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, default=Path('Figures'))
    if map_data:
        p.add_argument('--cities', type=Path, default=DATA_DIR / '01_global_city_thermal_results.csv')
        p.add_argument('--coordinates', type=Path)
        p.add_argument('--world', type=Path)
        p.add_argument('--statistics-only', action='store_true')
    return p


def table(path, sheet=None):
    path = Path(path)
    if path.suffix.lower() in ('.xlsx', '.xls'):
        return pd.read_excel(path, sheet_name=sheet if sheet is not None else 0, keep_default_na=False, na_values=[''])
    return pd.read_csv(path, keep_default_na=False, na_values=[''])


def aliases(d, mapping):
    d = d.copy()
    for target, options in mapping.items():
        if target not in d:
            for name in options:
                if name in d:
                    d = d.rename(columns={name: target})
                    break
    return d


def required(d, columns):
    missing = set(columns) - set(d.columns)
    if missing:
        raise ValueError('Missing columns: ' + ', '.join(sorted(missing)))
    if d.empty:
        raise ValueError('Empty source table')


def numeric(d, columns):
    required(d, columns)
    for c in columns:
        d[c] = pd.to_numeric(d[c], errors='raise')
    if not np.isfinite(d[columns].to_numpy(dtype=float)).all():
        raise ValueError('Non-finite values in ' + ', '.join(columns))
    return d


def city_table(path, extra=(), coordinates=None, spatial=True):
    d = aliases(table(path), {'city': ['city_id', 'City_ID'], 'longitude': ['lon', 'Lon', 'LONGITUDE', 'Longitude', 'POINT_X'], 'latitude': ['lat', 'Lat', 'LATITUDE', 'Latitude', 'POINT_Y'], 'UAH_mean': ['UAH_state', 'UAH_mean_2001_2024'], 'category': ['Category', 'joint_category']})
    if 'category' not in d:
        required(d, ['OUH_label', 'UAH_label'])
        if not d[['OUH_label', 'UAH_label']].isin(['UP', 'NS', 'DOWN']).all().all():
            raise ValueError('Invalid trend labels')
        u, h = d.OUH_label.eq('UP'), d.UAH_label.eq('UP')
        d['category'] = np.select([u & h, ~u & h, u & ~h], ['TP', 'FN', 'FP'], default='TN')
    required(d, ['city', 'category'] + list(extra))
    if d.city.isna().any() or d.city.duplicated().any() or not d.category.isin(CATEGORIES).all():
        raise ValueError('Invalid city identifiers or categories')
    if spatial:
        if coordinates is not None:
            q = aliases(table(coordinates), {'city': ['city_id', 'City_ID'], 'longitude': ['lon'], 'latitude': ['lat']})
            required(q, ['city', 'longitude', 'latitude'])
            d['city'] = d.city.astype(str)
            q['city'] = q.city.astype(str)
            d = d.drop(columns=['longitude', 'latitude'], errors='ignore').merge(q[['city', 'longitude', 'latitude']], on='city', how='left', validate='one_to_one')
        required(d, ['longitude', 'latitude'])
        numeric(d, ['longitude', 'latitude'])
        if not d.longitude.between(-180, 180).all() or not d.latitude.between(-90, 90).all():
            raise ValueError('Invalid longitude or latitude')
    return d


def geometry(path):
    import geopandas as gpd
    g = gpd.read_file(path)
    if g.empty or g.crs is None:
        raise ValueError('Geometry requires a defined CRS and nonempty features')
    return g.to_crs('EPSG:4326')


def map_axis(ax, world):
    ax.set_facecolor('#E9E9E9')
    world.plot(ax=ax, facecolor='white', edgecolor='#777777', linewidth=0.32, zorder=1)
    ax.set(xlim=(-180, 180), ylim=(-60, 85), aspect='equal')
    ax.set_xticks(np.arange(-135, 136, 45))
    ax.set_yticks([-45, 0, 45])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: '0°' if x == 0 else '%g°%s' % (abs(x), 'W' if x < 0 else 'E')))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: '0°' if y == 0 else '%g°%s' % (abs(y), 'S' if y < 0 else 'N')))
    ax.tick_params(labelsize=8, length=2)


def points(ax, d, label, color, size=2.5, zorder=3):
    ax.scatter(d.longitude, d.latitude, s=size, c=color, marker='o', linewidths=0, alpha=0.82, label=label, rasterized=True, zorder=zorder)


def panel(ax, label, x=-0.08, y=1.04):
    ax.text(x, y, label, transform=ax.transAxes, fontsize=12, fontweight='bold', va='bottom')


def clean(ax):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)


def save(fig, out, name):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / (name + '.pdf'), dpi=600, bbox_inches='tight')
    fig.savefig(out / (name + '.png'), dpi=600, bbox_inches='tight')
    plt.close(fig)
