import json,os,shutil
from PIL import Image
import numpy as np
D='data'
SAME=json.load(open(D+'/same.json'))
ORDER={'橘黃':'港邊日落 傍晚的雲 失焦的燈 夜裡的樹下 山腳的草地','粉紫':'退潮的日落 山邊的黃昏 河面上的鳥 枯枝','藍':'海平面上的雲 山裡的煙 淺浪 樹梢與藍天',
'綠':'林下的葉子 窗前的枝葉 抬頭看樹 稻穗 兩隻鴨子 起霧的山坡','淺色':'圓頂前的人群 樹蔭裡的石亭 廣場邊的樹 湖邊的尖塔','黑白':'背影 電車靠站 失焦的河岸 橋上的鳥'}
LEAD={'橘黃':'1396 1392 95 1031 198 268 234 1465 950 901 931 865 801 796 820 860 1365 1313 1685 318',
'粉紫':'1008 1009 1282 1399 246 745 747 166 162 132 183 273 1376 1377 757 1412 875',
'藍':'1667 181 180 17 167 243 209 221 992 996 997 1006 964 973 250 53 1443 1441 1505 165',
'綠':'11 1804 1805 1411 1418 1310 987 1663 1408 1307 1322 1686 1682 12 36 281 1824 848 157',
'淺色':'970 816 928 1535 1513 1520 1503 937 924 935 212 227 238 1745 1789 870 797 1038 849 1666',
'黑白':'564 341 353 385 392 405 441 486 515 532 555 587 606 628 652 682 1171 1209 1221 1255 1268 1554 1557 1570 1626 1160 584 366'}
TAGS={'水':(.35,'water_body ocean lake river beach harbour waterways sea waterfall'),'天空':(.55,'sky blue_sky night_sky'),'夕陽':(.3,'sunset_sunrise'),
'山':(.4,'mountain hill cliff'),'霧':(.35,'haze'),'草木':(.5,'plant tree foliage grass forest flower branch shrub palm_tree evergreen rice_field vegetation decorative_plant'),
'建築':(.4,'building house apartment castle tower church dome arch skyscraper balcony storefront roof door domicile cityscape alley'),'動物':(.35,'animal bird cat dog')}
size=json.load(open(D+'/size.json'));T={**json.load(open(D+'/tag0.json')),**json.load(open(D+'/tag1.json'))}
tone={str(i):c for i,c,k in json.load(open(D+'/all.json')) if k==1}
title,hand={},{}
for n,(f,t,g,_) in enumerate(json.load(open('photos.json'))):
    k=str(SAME.get(t,f'd{n}'));title[k]=t;hand[k]=g.split();tone[k]=next(c for c,v in ORDER.items() if t in v.split())
lead={i:c for c,v in LEAD.items() for i in v.split()}
tone.update({i:c for i,c in lead.items()});lead.update({k:tone[k] for k in title})
O=json.load(open('overrides.json'))
bad=[c for c in [*O['add'].values(),*O['tone'].values()] if c not in ORDER];assert not bad,bad
tone.update(O['add']);miss=set(O['tone'])-set(tone);assert not miss,miss
tone.update(O['tone']);title.update(O['title'])
lead={n:c for n,c in lead.items() if n not in O['tone']};lead.update({n:tone[n] for n in O['front']})
assert set(tone)==set(size),set(tone)^set(size)
V={n:(np.array(v[:3]),v[3]) for n,v in json.load(open(D+'/look.json')).items()}
def tags(n):
    if n in O['tags']: return O['tags'][n]
    if n in hand: return hand[n]
    d=T.get(n,{});o=[k for k,(c,w) in TAGS.items() if any(d.get(x,0)>c for x in w.split()) and not(k=='夕陽' and tone[n]=='黑白')]
    if d.get('_human',0)>.18 or d.get('crowd',0)>.4: o.append('人')
    if V[n][1]<BLUR: o.append('失焦')
    return o
BLUR=.12
def chain(g):
    if not g: return []
    o=['234' if '234' in g else max(g,key=lambda n:V[n][0][0])];r=sorted(set(g)-set(o))
    while r: n=min(r,key=lambda j:np.linalg.norm(V[j][0]-V[o[-1]][0]));o.append(n);r.remove(n)
    return o
out=[]
for c in ORDER:
    g=[n for n in tone if tone[n]==c and n not in O['hide']]
    for n in chain([n for n in g if n in lead])+chain([n for n in g if n not in lead]):
        w,h=size[n];out.append(dict(n=n,t=title.get(n,''),tone=c,g=tags(n),w=w,h=h))
os.makedirs('hidden',exist_ok=True)
used={p['n'] for p in out}
for a,b,want in(('site/photos','hidden',False),('hidden','site/photos',True)):
    for f in os.listdir(a):
        if f.endswith('.webp') and (f[:-7] in used)==want: shutil.move(f'{a}/{f}',f'{b}/{f}')
at={p['n']:p for p in out}
bad=[n for c,g in O['hang'].items() for n in g if n not in at or at[n]['tone']!=c];assert not bad,('hang',bad)
for n in sum(O['hang'].values(),[]):
    f=f'site/photos/{n}-h.webp'
    if not os.path.exists(f):
        im=Image.open(f'site/photos/{n}-l.webp');im.thumbnail((480,480),Image.LANCZOS);im.save(f,quality=82)
open('site/index.html','w').write(open('flow.template.html').read().replace('/*HANG*/',json.dumps(O['hang'],ensure_ascii=False,separators=(',',':'))).replace('/*DATA*/',json.dumps(out,ensure_ascii=False,separators=(',',':'))))
print(len(out),{c:sum(p['tone']==c for p in out) for c in ORDER},'portrait',sum(p['h']>p['w'] for p in out),{k:sum(k in p['g'] for p in out) for k in [*TAGS,'人','失焦']},'none',sum(not p['g'] for p in out))
miss=[f"{p['n']}-{z}" for p in out for z in 'sl' if not os.path.exists(f"site/photos/{p['n']}-{z}.webp")];print('missing',miss)
