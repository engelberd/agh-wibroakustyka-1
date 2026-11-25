"""RSS comparison from SVL spectral summaries. Raw files are immutable."""
from pathlib import Path
import csv,json,math
from export_svl import read
R=Path(__file__).resolve().parents[1];bs=chr(92)
F=[20,25,31.5,40,50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000,20000]
O=[31.5,63,125,250,500,1000,2000,4000,8000,16000]
W=[71.3,78.3,81.3,82.6,83.3,84.7,87.2,87.8,83.5,76.8]
AC=[-39.4,-26.2,-16.1,-8.6,-3.2,0,1.2,1,-1.1,-6.6]
energy=lambda vals:10*math.log10(sum(10**(x/10) for x in vals))
avg=lambda vals:energy(vals)-10*math.log10(len(vals))
def csvout(name,rows):
 with (R/'data/processed'/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def tex(name,rows):
 (R/'generated'/name).write_text('\n'.join(' & '.join(str(x) for x in row)+' '+bs*2 for row in rows)+'\n'+bs+'bottomrule\n')
num=lambda v:bs+'num{'+f'{v:.2f}'+'}'
meta={};spectra={};allrows=[]
for n in range(368,415):
 d,rows=read(R/f'data/raw/P{n}.SVL');assert d['date']=='2026-11-12' and d['duration_s']==20
 spectra[n]={f:energy(d['spectrum_Z_dB'][F.index(f)-1:F.index(f)+2]) for f in O}
 meta[n]={k:v for k,v in d.items() if k!='spectrum_Z_dB'}
 for f in O:allrows.append(dict(file=f'P{n}',frequency_Hz=f,LZeq_octave_dB=spectra[n][f]))
csvout('svl-octaves.csv',allrows);csvout('svl-summary.csv',list(meta.values()))
(R/'data/processed/svl-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
series=[('Środek 1',range(374,379),range(369,374),368),('Środek 2',range(379,384),range(389,394),368),('Środek 3',range(384,389),range(394,399),368),('Ściana',range(399,403),range(403,407),414),('Róg',range(407,410),range(410,413),413)]
results=[];details=[]
for name,machine,rss,bg in series:
 bands=[]
 for f,w,ac in zip(O,W,AC):
  corrected={};deltas=[];ks=[]
  for role,ids in [('machine',machine),('rss',rss)]:
   values=[]
   for n in ids:
    l=spectra[n][f];b=spectra[bg][f];delta=l-b;deltas.append(delta)
    k=-10*math.log10(1-10**(-delta/10)) if delta>0 else None
    details.append(dict(series=name,role=role,file=f'P{n}',background_file=f'P{bg}',frequency_Hz=f,Lraw_dB=l,Lbackground_dB=b,delta_dB=delta,K1_dB=k,valid_delta_ge3=delta>=3))
    values.append(l-k if k is not None else None)
    if k is not None:ks.append(k)
   corrected[role]=avg(values) if all(v is not None for v in values) else None
  lw=w-corrected['rss']+corrected['machine'] if all(v is not None for v in corrected.values()) else None
  bands.append(dict(frequency_Hz=f,LW_RSS_dB=w,A_correction_dB=ac,Lp_machine_dB=corrected['machine'],Lp_RSS_dB=corrected['rss'],LW_dB=lw,min_delta_dB=min(deltas),max_K1_dB=max(ks),valid=min(deltas)>=3))
 validbands=[x for x in bands if x['valid'] and x['frequency_Hz']>=125]
 lwa=energy([x['LW_dB']+x['A_correction_dB'] for x in validbands])
 results.append(dict(series=name,background_file=f'P{bg}',machine_files=list(machine),rss_files=list(rss),bands=bands,LWA_valid_bands_dB=lwa,valid_frequencies=[x['frequency_Hz'] for x in validbands]))
(R/'data/processed/results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n');csvout('background-corrections.csv',details)
tex('certificate.tex',[[str(f),num(w),num(ac)] for f,w,ac in zip(O,W,AC)])
tex('bands.tex',[[str(f)]+[num(x['bands'][i]['LW_dB'])+(' *' if not x['bands'][i]['valid'] else '') if x['bands'][i]['LW_dB'] is not None and x['bands'][i]['valid'] else '--' for x in results] for i,f in enumerate(O)])
tex('summary.tex',[[x['series'],str(len(x['machine_files'])),num(avg([meta[n]['LAeq_dB'] for n in x['machine_files']])),num(avg([meta[n]['LAeq_dB'] for n in x['rss_files']])),num(x['LWA_valid_bands_dB'])] for x in results])
tex('background.tex',[[str(f)]+[num(spectra[n][f]) for n in [368,414,413]] for f in O])
tex('raw-levels.tex',[[f'P{n}',num(meta[n]['LAeq_dB']),num(meta[n]['LZeq_dB'])] for n in meta])
# Compact point-wise audit and octave values are in CSV; report includes all LAeq.
with (R/'data/processed/power-for-report7.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['series','frequency_Hz','LW_dB','valid_background'])
 for x in results:
  for b in x['bands']:w.writerow([x['series'],b['frequency_Hz'],b['LW_dB'],b['valid']])
for x in results:print(x['series'],x['LWA_valid_bands_dB'],[(b['frequency_Hz'],round(b['min_delta_dB'],1)) for b in x['bands'] if not b['valid']])
ids=list(meta)
tex('point-audit.tex',[[f'P{ids[i]}',num(meta[ids[i]]['LAeq_dB']),num(meta[ids[i]]['LZeq_dB'])]+([f'P{ids[i+24]}',num(meta[ids[i+24]]['LAeq_dB']),num(meta[ids[i+24]]['LZeq_dB'])] if i+24<len(ids) else ['','','']) for i in range(24)])
csvout('power-spectrum.csv',[dict(frequency_Hz=f,centre=avg([x['bands'][i]['LW_dB'] for x in results[:3]]),wall=results[3]['bands'][i]['LW_dB'],corner=results[4]['bands'][i]['LW_dB']) for i,f in enumerate(O) if f>=125])
