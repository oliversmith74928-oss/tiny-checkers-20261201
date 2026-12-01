import json,os,sys
import urllib.request as u
U=os.environ["MAKEFUN_ENV_URL"]
def post(p,b):
 try:
  with u.urlopen(u.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})) as s:return json.load(s)
 except Exception as e:sys.exit(e)
F="abcdefgh";R=[q//4 for q in range(32)];C=[(q%4)*2+R[q]%2 for q in range(32)]
D=((1,-1),(1,1),(-1,-1),(-1,1));T=[[-1]*8 for _ in range(32)]
for q in range(32):
 for d in range(4):
  dr,df=D[d];r1,f1=R[q]+dr,C[q]+df
  if 0<=r1<8 and 0<=f1<8:T[q][d]=r1*4+f1//2
  r2,f2=r1+dr,f1+df
  if 0<=r2<8 and 0<=f2<8:T[q][d+4]=r2*4+f2//2
CR=[0xF0000000,15];MV=100;KV=250;MATE=100000;NODES=10000
ADV=[0,0,2,4,7,11,16,0];MP=[0]*32;KP=[0]*32
for q in range(32):
 r,f=R[q],C[q];m=ADV[r]
 if 2<=r<=5 and 2<=f<=5:m+=3
 if f==0 or f==7:m-=1
 if r==0:m+=[0,0,8,0,4,0,8,0][f]
 MP[q]=m;KP[q]=3*(min(f,7-f)+min(r,7-r))-6
def jumps(q,occ,them,kg,ds,path,caps,cr):
 out=[]
 for d in ds:
  t=T[q][d+4]
  if t<0 or occ&(1<<t):continue
  m=T[q][d]
  if not them&(1<<m):continue
  c2=caps|(1<<m)
  if not kg and cr&(1<<t):out.append((path+(t,),c2,1))
  else:out+=jumps(t,occ&~(1<<m),them&~(1<<m),kg,ds,path+(t,),c2,cr)
 if not out and caps:out.append((path,caps,0))
 return out
def gen(b,w,k,side):
 us=b if side>0 else w;them=w if side>0 else b;occ=b|w;cr=CR[0 if side>0 else 1]
 jm=[];sm=[];m=us
 while m:
  l=m&-m;q=l.bit_length()-1;m^=l;kg=k&l
  ds=range(4) if kg else range(2) if side>0 else range(2,4)
  jm+=jumps(q,occ&~l,them,kg,ds,(q,),0,cr)
  for d in ds:
   t=T[q][d]
   if t>=0 and not occ&(1<<t):sm.append(((q,t),0,1 if not kg and cr&(1<<t) else 0))
 return jm or sm
def appl(b,w,k,side,m):
 p,c,cr=m;f=p[0];t=p[-1]
 if side>0:nb=(b&~(1<<f))|(1<<t);nw=w&~c
 else:nw=(w&~(1<<f))|(1<<t);nb=b&~c
 nk=k&~(1<<f)&~c
 if cr or k&(1<<f):nk|=1<<t
 return nb,nw,nk
def ev(b,w,k):
 s=mat=0
 for m,sg in((b,1),(w,-1)):
  while m:
   l=m&-m;q=l.bit_length()-1;m^=l
   if sg<0:q=31-q
   if k&l:v=KV+KP[q];mat+=sg*KV
   else:v=MV+MP[q];mat+=sg*MV
   s+=sg*v
 return s+mat*(24-(b|w).bit_count())//96
TT={};HIS={};KIL=[[0,0] for _ in range(128)];NOD=0;LIM=0
class Ab(Exception):pass
def srch(b,w,k,side,depth,al,be,ply,quiet,left):
 global NOD
 NOD+=1
 if NOD>LIM:raise Ab
 if quiet>=40 or ply>=left:return 0
 key=(b,w,k,side,quiet);e=TT.get(key);ttm=0
 if e and e[0]>=depth:
  if e[2]==1:return e[1]
  if e[2]==2 and e[1]>al:al=e[1]
  if e[2]==3 and e[1]<be:be=e[1]
  if al>=be:return e[1]
  ttm=e[3]
 mv=gen(b,w,k,side)
 if not mv:return -MATE+ply
 if depth<=0:
  s=ev(b,w,k)
  if side<0:s=-s
  if s>=be:return be
  if s>al:al=s
  if not mv[0][1]:return al
 best=-MATE if depth>0 else al;bm=0;fl=3
 mv.sort(key=lambda m:-(m[1].bit_count()*1000+(m[0]==ttm)*100000+(m[0] in KIL[ply])*50000+HIS.get(m[0],0)))
 for m in mv:
  nb,nw,nk=appl(b,w,k,side,m)
  s=-srch(nb,nw,nk,-side,depth-1,-be,-al,ply+1,0 if m[1] else quiet+1,left)
  if s>best:best=s;bm=m[0]
  if best>al:al=best;fl=1
  if al>=be:
   fl=2
   if not m[1] and not m[2]:
    if KIL[ply][0]!=bm:KIL[ply][1]=KIL[ply][0];KIL[ply][0]=bm
    HIS[bm]=HIS.get(bm,0)+depth*depth+1
   break
 if depth>0 and left-ply>128:TT[key]=(depth,best,fl,bm)
 return best
def choose(b,w,k,side,quiet,left):
 global NOD,LIM
 mv=gen(b,w,k,side)
 if len(mv)==1:return mv[0]
 best=mv[0]
 NOD=0;LIM=NODES
 for d in range(1,11):
  try:
   al=-MATE;be=MATE;bb=None;bs=-MATE
   mv.sort(key=lambda m:0 if m==best else 1)
   for m in mv:
    nb,nw,nk=appl(b,w,k,side,m)
    s=-srch(nb,nw,nk,-side,d-1,-be,-al,1,0 if m[1] else quiet+1,left)
    if s>bs:bs=s;bb=m
    if s>al:al=s
   best=bb
   if bs>=MATE-100:break
  except Ab:break
 return best
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  f=g["position"].split();b=w=k=0
  for i,c in enumerate(f[0]):
   v=1<<i
   if c in "bB":b|=v
   if c in "wW":w|=v
   if c in "BW":k|=v
  side=1 if f[1]=='b' else -1
  m=choose(b,w,k,side,int(f[2]),400-g["plies"])
  g=post("/move",{"game":g["game"],"move":"".join(F[C[q]]+str(R[q]+1) for q in m[0])})
 print(g['game'],g['outcome'],file=sys.stderr)
