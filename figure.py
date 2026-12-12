import pandas as pd, numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
d=pd.read_csv('daily.csv');fig,axs=plt.subplots(2,1,figsize=(10,6.6))
fig.subplots_adjust(top=.79,bottom=.17,hspace=.48,left=.10,right=.96)
ink='#142f42';blue='#437d98';red='#c74619'
fig.text(.055,.926,'Two eclipse dates stand out in stream temperatures',fontsize=20,weight='bold',color=ink)
fig.text(.055,.869,'Each bar shows how much daytime warming slowed relative to nearby hours and a typical day.',fontsize=12,color=ink)
for ax,(day,a),n,date in zip(axs,d[d.window=='main'].groupby('event'),[29,35],['21 August 2017','8 April 2024']):
 ax.axhline(0,color=ink,lw=.8);ax.bar(a.offset,a.score,color=[red if x==0 else blue for x in a.offset],width=.76)
 ax.set_xlim(-15.65,15.65);ax.set_ylim(-.17,.585);ax.set_yticks([-.1,0,.2,.4],labels=['−0.1','0','0.2','0.4']);ax.set_xticks(range(-15,16,5))
 ax.set_title(f'{date}    /    {n} stream gauges',loc='left',color=ink,weight='bold',size=13,pad=6)
 ax.spines[:].set_visible(False);ax.tick_params(length=0,colors=ink);ax.set_ylabel('Score (°C)',color=ink)
 z=a.iloc[15].score;ax.text(.8,z-.035,f'+{z:.2f} °C    ·    eclipse day',color=red,weight='bold',size=12)
 assert a.score.min()>=-.17
fig.text(.53,.096,'Days before or after the eclipse',ha='center',color=ink,fontsize=11)
fig.text(.055,.032,'Source: USGS continuous water temperature, parameter 00010. The score compares temperature changes over intervals with a target of 75 minutes.',fontsize=9,color=ink)
fig.savefig('river-shadow.png',dpi=175)
