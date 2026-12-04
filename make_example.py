"""Build an original synthetic campaign exhibit, standard library only."""
from pathlib import Path
import csv
from decimal import Decimal
from xml.sax.saxutils import escape
p=Path(__file__).resolve().parent
rows=[('A',1000,1250),('B',1000,800),('C',1000,950)]
with (p/'synthetic_campaign_data.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['campaign','media_spend_usd','mature_payout_usd','payout_to_spend','media_only_contribution_usd'])
    for name,spend,payout in rows:w.writerow([name,spend,payout,str(Decimal(payout)/Decimal(spend)),payout-spend])
assert sum(r[1] for r in rows)==sum(r[2] for r in rows)==3000
assert sum(r[2]>r[1] for r in rows)==1
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675" role="img" aria-labelledby="title desc">','<title id="title">Only campaign A exceeds media-spend break-even</title>','<desc id="desc">Synthetic: payout-to-spend A 1.25, C 0.95, B 0.80; overall 1.00. All-in economics unknown.</desc>','<rect width="1200" height="675" fill="#FFFFFF"/>']
def text(x,y,s,size=22,fill='#334B5C',weight='normal',anchor='start'):
    parts.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')
text(54,51,'ILLUSTRATIVE DATA — NOT COMPANY PERFORMANCE',16,'#4A6578','bold')
text(54,105,'Only campaign A exceeds media-spend break-even',36,'#0B2540','bold')
text(54,142,'Mature payout ÷ media spend, USD; three hypothetical campaigns',23)
origin=180;scale=490
for t in [0,.5,1,1.5]:
    x=origin+scale*t
    parts.append(f'<line x1="{x}" y1="211" x2="{x}" y2="474" stroke="#E6EDF1" stroke-width="2"/>')
    text(x,505,f'{t:.1f}x',19,anchor='middle')
for i,(name,spend,payout) in enumerate(sorted(rows,key=lambda r:r[2],reverse=True)):
    y=237+i*79;ratio=payout/spend; fill='#175D8D' if name=='A' else '#AAB6BF'
    parts.append(f'<rect x="{origin}" y="{y}" width="{ratio*scale}" height="48" fill="{fill}"/>')
    text(148,y+32,name,24,weight='bold',anchor='end');text(origin+ratio*scale+12,y+32,f'{ratio:.2f}x',23,weight='bold')
x=origin+scale
parts.append(f'<line x1="{x}" y1="208" x2="{x}" y2="474" stroke="#334B5C" stroke-width="2" stroke-dasharray="7 5"/>')
text(x,196,'1.00x threshold',18,anchor='middle')
text(54,565,'Aggregate 1.00x. Additional costs and incremental effects are unknown.',24,'#0B2540','bold')
parts.append('<line x1="54" y1="601" x2="1146" y2="601" stroke="#E6EDF1"/>')
text(54,632,'Source: synthetic_campaign_data.csv | Each campaign spends $1,000 | Media-only threshold',17)
parts.append('</svg>');(p/'synthetic_campaign_exhibit.svg').write_text('\n'.join(parts))
