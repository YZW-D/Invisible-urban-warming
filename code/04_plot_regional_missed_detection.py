import numpy as np
from plot_utils import DATA_DIR
import matplotlib.pyplot as plt
from plot_utils import parser, city_table, geometry, table, aliases, required, numeric, map_axis, points, panel, clean, save, COLORS


def main():
    p=parser(True)
    p.add_argument('--regional-results', default=DATA_DIR / '09_region_mechanism_summary.csv')
    p.add_argument('--regional-correlations', default=DATA_DIR / '10_region_correlation.csv')
    p.add_argument('--regions')
    p.add_argument('--region-key',default='IPCC_region')
    p.add_argument('--region-label',default=None)
    a=p.parse_args()
    cities=city_table(a.cities,['IPCC_region'], coordinates=a.coordinates, spatial=not a.statistics_only)
    r=aliases(table(a.regional_results),{'conditional_miss_rate':['CMR'],'TP_FN_n':['UAH_up_n'],'FN_proportion_all':['FN_share','FN_fraction']})
    cols=['conditional_miss_rate','TP_FN_n','mean_NRH_slope','NRH_negative_share','mean_NRH_IAV','FN_proportion_all']
    required(r,['IPCC_region']+cols); numeric(r,cols)
    if r.IPCC_region.duplicated().any() or not r[['conditional_miss_rate','NRH_negative_share','FN_proportion_all']].apply(lambda s:s.between(0,1).all()).all() or (r.TP_FN_n<=0).any(): raise ValueError('Invalid regional results')
    corr=aliases(table(a.regional_correlations),{'x_variable':['variable'],'spearman_rho':['rho'],'p_value':['p']})
    required(corr,['x_variable','spearman_rho','p_value']); numeric(corr,['spearman_rho','p_value'])
    if corr.x_variable.duplicated().any(): raise ValueError('Duplicate correlation variables')
    corr=corr.set_index('x_variable')
    fig=plt.figure(figsize=(11,8 if a.statistics_only else 11))
    gs=fig.add_gridspec(2,2,hspace=.44,wspace=.38) if a.statistics_only else fig.add_gridspec(3,2,height_ratios=[1.05,1,1],hspace=.44,wspace=.38)
    if not a.statistics_only:
        if a.world is None or a.regions is None: raise ValueError('--world and --regions are required for maps')
        geo=geometry(a.regions); required(geo,[a.region_key]+([a.region_label] if a.region_label else [])); geo=geo.dissolve(by=a.region_key,as_index=False)
        geo=geo.merge(r,left_on=a.region_key,right_on='IPCC_region',how='inner')
        if set(geo.IPCC_region)!=set(r.IPCC_region): raise ValueError('IPCC polygon keys do not match regional table')
        ax=fig.add_subplot(gs[0,:]); map_axis(ax,geometry(a.world)); geo.boundary.plot(ax=ax,color='#66758A',linewidth=.55,zorder=2)
        points(ax,cities[~cities.category.isin(['TP','FN'])],'Other cities','#B0B0B0',1.4)
        for cat in ['FN','TP']: points(ax,cities[cities.category==cat],cat,COLORS[cat],2.2,zorder=4)
        for _,row in geo.iterrows():
            pos=row.geometry.representative_point(); x,y=pos.x,pos.y
            if not (-180<x<180 and -60<y<85): continue
            for j,(value,color) in enumerate([(row.FN_proportion_all,'#D0BE86'),(row.conditional_miss_rate,'#BDA9A3'),(row.mean_NRH_IAV,'#998176')]):
                ax.bar(x+(j-1)*1.6,float(value)*7,bottom=y,width=1.3,color=color,alpha=.8,zorder=5)
            if a.region_label:
                ax.text(x,y-1.5,str(row[a.region_label]),fontsize=4.7,ha='center',va='top',zorder=6)
        from matplotlib.patches import Patch
        h,l=ax.get_legend_handles_labels(); h += [Patch(color=c) for c in ['#D0BE86','#BDA9A3','#998176']]; l += ['FN proportion','Conditional miss rate','Mean NRH IAV (°C)']
        ax.legend(h,l,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.15),frameon=False,fontsize=8,markerscale=2)
        panel(ax,'A',-.025)
    b=fig.add_subplot(gs[-2:,0]); clean(b); s=r.sort_values('conditional_miss_rate',ascending=True); y=np.arange(len(s))
    b.barh(y,s.conditional_miss_rate,color='#C4BBA0'); b.set_yticks(y); b.set_yticklabels(s.IPCC_region,fontsize=6.5); b.set(xlabel='Conditional miss rate',xlim=(0,1.12)); panel(b,'B',-.24)
    for yi,v in zip(y,s.conditional_miss_rate): b.text(v+.012,yi,'%.2f'%v,va='center',fontsize=6)
    for i,(v,title,label) in enumerate([('mean_NRH_slope','Mean NRH Sen slope (°C yr⁻¹)','C'),('NRH_negative_share','Share of cities with negative NRH slope','D')]):
        c=fig.add_subplot(gs[i if a.statistics_only else i+1,1]); clean(c)
        c.scatter(r[v],r.conditional_miss_rate,s=np.sqrt(r.TP_FN_n)*8,color='#2C8AB3',alpha=.8,edgecolors='white',linewidths=.4)
        c.set(xlabel=title,ylabel='Conditional miss rate',ylim=(-.03,1.03)); panel(c,label)
        if v=='NRH_negative_share': c.set_xlim(-.03,1.03)
        for _,row in r.iterrows():
            if row.TP_FN_n>=r.TP_FN_n.quantile(.75) or row.conditional_miss_rate<=r.conditional_miss_rate.quantile(.15) or row.conditional_miss_rate>=r.conditional_miss_rate.quantile(.85):
                c.annotate(str(row.IPCC_region),(row[v],row.conditional_miss_rate),xytext=(3,3),textcoords='offset points',fontsize=5.5)
        rho,pv=corr.loc[v,['spearman_rho','p_value']]; ps='P < 0.001' if pv<.001 else 'P = %.3f'%pv
        c.text(.05 if i==0 else .72,.06,'ρ = %.3f\n%s'%(rho,ps),transform=c.transAxes,fontsize=8,bbox={'facecolor':'white','alpha':.8,'edgecolor':'none'})
    save(fig,a.out,'Figure_4_BCD' if a.statistics_only else 'Figure_4')


if __name__=='__main__':
    main()
