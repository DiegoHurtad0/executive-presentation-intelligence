import json, csv
from pathlib import Path
P=Path(__file__).parent
palettes={
'A':{'navy_900':'#0B2540','navy_700':'#123B5D','blue_600':'#175D8D','blue_500':'#1D76A7','slate_700':'#334B5C','slate_600':'#4A6578','teal_400':'#24A6B7','surface':'#F4F7F9','line':'#E6EDF1','background':'#FFFFFF'},
'B':{'primary':'#202124','accent':'#991F36','secondary_accent':'#C53D50','secondary_text':'#52606D','neutral':'#D9DEE3','surface':'#F7F5F6','background':'#FFFFFF'},
'C':{'primary':'#103C35','accent':'#007F5F','secondary_accent':'#36A681','secondary_text':'#455C55','neutral':'#DCECE5','surface':'#F1F7F4','background':'#FFFFFF'},
'D':{'primary':'#171F2C','secondary':'#34465A','accent':'#A18450','secondary_text':'#58616C','neutral':'#E9E5DE','surface':'#F3F1EC','background':'#FAF9F6'},
'E':{'primary':'#172B4D','accent':'#315EA8','secondary_accent':'#087E8B','secondary_text':'#475569','neutral':'#CBD5E1','surface':'#F4F7FB','background':'#FFFFFF'},
'F':{'primary':'#15182E','accent':'#5145CD','secondary_accent':'#087E8B','secondary_text':'#4C5673','neutral':'#A3ADD0','surface':'#F7F8FC','background':'#FFFFFF'},
}
semantic={'positive':('#166534','#EAF5ED'),'negative':('#B42318','#FDECEA'),'warning':('#92400E','#FFF4DF'),'information':('#1D4E89','#EAF2FB'),'unknown':('#64748B','#F1F5F9')}
def lum(h):
    rgb=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),rgb))
def contrast(a,b):
    x,y=sorted((lum(a),lum(b)));return (y+.05)/(x+.05)
assert contrast('#000000','#FFFFFF')==21
assert contrast('#FFFFFF','#FFFFFF')==1
rows=[]
for name,p in palettes.items():
    for t,v in p.items():
        if t=='background':continue
        for bg in ('background','surface'):
            r=contrast(v,p[bg]); rows.append((name,t,v,bg,p[bg],f'{r:.4f}',r>=4.5,r>=3))
for name,(fg,bg) in semantic.items():
    r=contrast(fg,bg);rows.append(('semantic',name,fg,'surface',bg,f'{r:.4f}',r>=4.5,r>=3))
with (P/'contrast_results.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['palette','token','foreground','background_role','background','ratio','normal_text_4_5','large_text_3']);w.writerows(rows)
(P/'design_tokens_proposed.json').write_text(json.dumps({'status':'proposed; contrast only','palettes':palettes,'semantic':{k:{'text':v[0],'surface':v[1]} for k,v in semantic.items()}},indent=2)+'\n')
for name,t,fg,bgrole,bg,r,p,q in rows:
    if bgrole=='background' or name=='semantic':print(name,t,fg,r)
print('proposed replacements: teal',contrast('#087E8B','#FFFFFF'),'green',contrast('#007F5F','#FFFFFF'),'gold',contrast('#785E30','#FAF9F6'),'unknown',contrast('#475569','#F1F5F9'))
