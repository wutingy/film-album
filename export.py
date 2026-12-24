import json,os
from multiprocessing import Pool
from PIL import Image,ImageOps
D='data';O='site/photos/'
W=json.load(open('private/paths.json'));R,S=W['film'],W['first']
ROT={118,120,202,214,226,501}
SAME=json.load(open(D+'/same.json'))
fs=json.load(open('private/files.json'))
J=[(str(i),R+fs[i]) for i,c,k in json.load(open(D+'/all.json')) if k==1]
V=json.load(open('overrides.json'));A=set(V['add']);J+=[(n,R+fs[int(n)]) for n in sorted(A-{a for a,_ in J})]
have={int(a) for a,_ in J};assert set(SAME.values())<=have,set(SAME.values())-have
J+=[(f'd{n}',S+x[0]) for n,x in enumerate(json.load(open('photos.json'))) if x[1] not in SAME]
SZ=json.load(open(D+'/size.json'))
def run(a):
    n,p=a
    if n in V['hide']: return n,*SZ[n]
    o=[O+f'{n}-{z}.webp' for z in 'sl']
    if all(map(os.path.exists,o)): 
        return n,*Image.open(o[1]).size
    im=Image.open(p);im.draft('RGB',(1700,1700));im=ImageOps.exif_transpose(im).convert('RGB')
    if n.isdigit() and int(n) in ROT: im=im.rotate(90,expand=True)
    im.thumbnail((1600,1600),Image.LANCZOS)
    for f,w,q in((o[1],1600,76),(o[0],800,74)):
        c=im if w==1600 else im.copy()
        if w<1600:c.thumbnail((w,w),Image.LANCZOS)
        c.save(f+'.tmp','WEBP',quality=q,method=2);os.replace(f+'.tmp',f)
    return n,*im.size
if __name__=='__main__':
    os.makedirs(O,exist_ok=True)
    with Pool(max(2,os.cpu_count()-2)) as p:r=p.map(run,J,4)
    json.dump({n:[w,h] for n,w,h in r},open(D+'/size.json','w'));print(len(r))
