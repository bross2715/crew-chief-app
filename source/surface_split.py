"""Flag target-line points that run off the asphalt (curb, paint, run-off) using the overlay pack art (COTA_full.png),
split each turn's tg pieces into 'green_off' (off asphalt) and 'green_solid', and store a mask helper for fl_surface.py.
Asphalt colors #353a40 road, #494f53 street (6A, 6B shortcut). px = 1.055*x + 982, 1.055*(-y) + 458 (pack world_to_asset).
Usage: python3 -I source/surface_split.py"""
import json,cv2,numpy as np
im=cv2.cvtColor(cv2.imread('source/art/COTA_full.png'),cv2.COLOR_BGR2RGB).astype(int)
def near(c,tol=14): return (abs(im[...,0]-c[0])<tol)&(abs(im[...,1]-c[1])<tol)&(abs(im[...,2]-c[2])<tol)
M=(near((0x35,0x3a,0x40))|near((0x49,0x4f,0x53))).astype(np.uint8)
M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); M=cv2.dilate(M,np.ones((3,3),np.uint8)).astype(bool)
cv2.imwrite('/tmp/asphalt_mask.png',M.astype(np.uint8)*255)
def on_asphalt(x,y):
    k=4/3; px=int(round(k*(1.055*x+982))); py=int(round(k*(1.055*(-y)+458)))
    return bool(M[py,px]) if 0<=py<M.shape[0] and 0<=px<M.shape[1] else False
def flags(P,minrun=4):
    f=[not on_asphalt(x,y) for x,y in P]
    # remove runs shorter than minrun
    i=0
    while i<len(f):
        j=i
        while j<len(f) and f[j]==f[i]: j+=1
        if j-i<minrun and 0<i and j<len(f): 
            for k in range(i,j): f[k]=f[i-1]
        i=j
    return f
if __name__=='__main__':
    D=json.load(open('data.json')); t=[x for x in D['tracks'] if x['track']=='COTA'][0]; G=t['corners']['geo']; tot=off=0
    for k,g in G.items():
        if 'tg' not in g: continue
        out=[]
        for sty,P in g['tg']['s']:
            if sty=='grey_dotted': out.append([sty,P]); continue
            f=flags(P); cur=[P[0]]; cf=f[0]
            for i in range(1,len(P)):
                if f[i]==cf: cur.append(P[i])
                else:
                    cur.append(P[i]); out.append(['green_off' if cf else 'green_solid',cur]); cur=[P[i]]; cf=f[i]
            out.append(['green_off' if cf else 'green_solid',cur]); tot+=len(P); off+=sum(f)
        g['tg']['s']=out
        print(k,'off-asphalt pts',sum(1 for s in out if s[0]=='green_off' for _ in s[1]))
    json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False); print('share off asphalt %.1f%%'%(100*off/tot))
