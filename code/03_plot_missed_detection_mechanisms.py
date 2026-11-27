import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.special import expit
from plot_utils import DATA_DIR, parser, table, aliases, numeric, required, clean, panel, save


def main():
    p = parser()
    p.add_argument('--data-dir', default=DATA_DIR)
    a = p.parse_args()
    from pathlib import Path
    data = Path(a.data_dir)
    groups = aliases(table(data / '04_iav_group_detection_summary.csv'), {'OUH_up_share':['OUH_warming_share'], 'UAH_up_share':['UAH_warming_share'], 'CMR':['conditional_miss_rate']})
    groups = numeric(groups, ['mean_NRH_IAV','OUH_up_share','UAH_up_share','CMR']).sort_values('mean_NRH_IAV')
    if len(groups) != 6 or not groups[['OUH_up_share','UAH_up_share','CMR']].apply(lambda s:s.between(0,1).all()).all():
        raise ValueError('Expected six IAV groups and proportions in [0, 1]')
    comp = table(data / '05_tp_fn_signal_structure_values.csv')
    required(comp,['variable','category','median','q25','q75'])
    comp['variable'] = comp.variable.replace({'UAH_to_background_variability_ratio':'ratio'})
    numeric(comp,['median','q25','q75'])
    coef = aliases(table(data / '06_model_b_logistic_coefficients.csv'),{'coefficient':['coef']})
    required(coef,['term','coefficient']); numeric(coef,['coefficient'])
    coef['term'] = coef.term.replace({'const':'intercept','z_ratio':'ratio','z_UAH_to_background_variability_ratio':'ratio','UAH_to_background_variability_ratio':'ratio','z_NRH_slope':'NRH_slope'})
    if coef.term.duplicated().any(): raise ValueError('Duplicate model terms')
    params = coef.set_index('term').coefficient
    val = table(data / '08_logistic_10fold_validation_summary.csv'); required(val,['model','OOF_AUC'])
    val = val[val.model.astype(str).str.contains('B_ratio_NRH_slope',regex=False)]
    if len(val) != 1: raise ValueError('Expected one main-model validation row')
    auc = float(val.iloc[0].OOF_AUC)
    if not 0 <= auc <= 1: raise ValueError('Invalid AUC')
    fig = plt.figure(figsize=(10,7)); gs = fig.add_gridspec(2,2,wspace=.35,hspace=.55)
    x = np.arange(6); ticks = ['Bin %d\n%.2f' % (i+1,v) for i,v in enumerate(groups.mean_NRH_IAV)]
    ax = fig.add_subplot(gs[0,0]); clean(ax)
    ax.plot(x,groups.OUH_up_share,'o-',color='#B72F38',label='OUH ↑'); ax.plot(x,groups.UAH_up_share,'s-',color='#1775A8',label='UAH ↑')
    ax.set_xticks(x); ax.set_xticklabels(ticks); ax.set(xlabel='IAV bins (low to high, °C)',ylabel='Warming-detection share',ylim=(0,1)); ax.legend(frameon=False); panel(ax,'A')
    b = fig.add_subplot(gs[0,1]); clean(b); b.plot(x,groups.CMR,'o-',color='#D59B26')
    for xi,y in zip(x,groups.CMR): b.text(xi,y+.025,'%.2f'%y,ha='center',fontsize=8)
    b.set_xticks(x); b.set_xticklabels(ticks); b.set(xlabel='IAV bins (low to high, °C)',ylabel='Conditional miss rate',ylim=(0,1)); panel(b,'B')
    inner = gs[1,0].subgridspec(1,4,wspace=.65)
    for i,(v,title) in enumerate([('UAH_slope','UAH Sen slope\n(°C yr⁻¹)'),('NRH_IAV','NRH IAV\n(°C)'),('NRH_slope','NRH Sen slope\n(°C yr⁻¹)'),('ratio','UAH / background\nvariability (yr⁻¹)')]):
        c = fig.add_subplot(inner[0,i]); clean(c); q = comp[comp.variable==v].set_index('category')
        if len(q)!=2 or set(q.index)!={'TP','FN'}: raise ValueError('Expected TP and FN for '+v)
        q=q.loc[['TP','FN']]; med=q['median'].to_numpy(); err=np.vstack([med-q.q25.to_numpy(),q.q75.to_numpy()-med])
        if (err<0).any(): raise ValueError('Invalid quartiles for '+v)
        c.errorbar([0,1],med,yerr=err,fmt='o',capsize=3,color='#277E9E'); c.set_xlim(-.32,1.32); c.set_xticks([0,1]); c.set_xticklabels(['TP','FN']); c.set_title(title,fontsize=7.5); c.tick_params(labelsize=7)
        if i==0: c.set_ylabel('Median and IQR'); panel(c,'C',-.65)
    d = fig.add_subplot(gs[1,1]); clean(d); z=np.linspace(-2.5,2.5,200)
    for v,label,color,style in [('ratio','UAH-to-background variability ratio','#24784B','-'),('NRH_slope','NRH Sen slope','#88744F','--')]:
        d.plot(z,expit(params['intercept']+params[v]*z),style,color=color,label=label)
    d.set(xlabel='Standardized predictor value',ylabel='Fitted FN probability',ylim=(0,1),xlim=(-2.5,2.5)); d.legend(frameon=False,fontsize=7,loc='upper right'); d.text(.05,.08,'10-fold CV AUC = %.3f'%auc,transform=d.transAxes,fontsize=8); panel(d,'D')
    save(fig,a.out,'Figure_3')


if __name__ == '__main__':
    main()
