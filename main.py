import json,os,urllib.request as W
U=os.environ["MAKEFUN_ENV_URL"]
R=[i>>2 for i in range(32)]
F=[(i&3)*2+(i>>2&1) for i in range(32)]
ST=[];JP=[];MID={}
for i in range(32):
 s=[];j=[]
 for dr,df in[(1,-1),(1,1),(-1,-1),(-1,1)]:
  r1,f1=R[i]+dr,F[i]+df
  if 0<=r1<8 and 0<=f1<8:
   m=r1*4+(f1-(r1&1))//2;s.append(m)
   r2,f2=r1+dr,f1+df
   if 0<=r2<8 and 0<=f2<8:
    l=r2*4+(f2-(r2&1))//2;j.append(l);MID[i*32+l]=m
   else:j.append(-1)
  else:s.append(-1);j.append(-1)
 ST.append(s);JP.append(j)
PD={1:(0,1),3:(2,3)}
PD[2]=PD[4]=(0,1,2,3)

def caps(b,i,sd,o,pth):
 pc=b[i];hit=0
 for d in PD[pc]:
  m=ST[i][d];l=JP[i][d]
  if l>=0 and not b[l] and b[m] and (b[m]-1)//2!=sd:
   cp=b[m];b[m]=0;b[i]=0
   if pc%2 and R[l]==(0 if pc==3 else 7):
    b[l]=pc+1;o.append(pth+(l,))
   else:
    b[l]=pc
    if not caps(b,l,sd,o,pth+(l,)):o.append(pth+(l,))
   b[i]=pc;b[m]=cp;b[l]=0;hit=1
 return hit

def gen(b,sd):
 o=[]
 own=[i for i in range(32) if b[i] and (b[i]-1)//2==sd]
 for i in own:caps(b,i,sd,o,(i,))
 if o:return o,1
 for i in own:
  for d in PD[b[i]]:
   l=ST[i][d]
   if l>=0 and not b[l]:o.append((i,l))
 return o,0

def apply(b,mv):
 og=b[mv[0]];p=og;tk=[];cur=mv[0]
 for nx in mv[1:]:
  md=MID.get(cur*32+nx)
  if md is not None:tk.append((md,b[md]));b[md]=0
  cur=nx
 b[mv[0]]=0;last=mv[-1]
 if p==1 and R[last]==7:p=2
 elif p==3 and R[last]==0:p=4
 b[last]=p
 return tk,og

def undo(b,mv,tk,og):
 b[mv[-1]]=0;b[mv[0]]=og
 for md,v in tk:b[md]=v
ADV=[0,1,3,6,10,15,21]
BG=[0,0,6,0,3,0,6,0]
KV=200

def ev(b):
 s=0;mat=0;n=0
 for i in range(32):
  p=b[i]
  if not p:continue
  n+=1;r=R[i];f=F[i]
  c=(4 if 2<=r<=5 and 2<=f<=5 else 0)-(2 if f in(0,7) else 0)
  sg=1 if p<3 else -1
  if p%2:
   rr=r if p==1 else 7-r
   g=BG[f] if rr==0 else 0
   v=100+ADV[rr]+c+g
   s+=sg*v;mat+=sg*100
  else:
   v=KV+4*(min(f,7-f)+min(r,7-r))-10
   s+=sg*v;mat+=sg*KV
 return s+mat*(24-n)//24

TT={}
HIST=[0]*2048


Abort=Exception

def order(b,mvs,ttm,sd):
 def sc(m):
  if m==ttm:return 1<<30
  v=0;cur=m[0]
  for nx in m[1:]:
   md=MID.get(cur*32+nx)
   if md is not None:v+=300 if b[md]%2==0 else 100
   cur=nx
  if v:return(1<<20)+v
  return HIST[sd*1024+m[0]*32+m[-1]]
 mvs.sort(key=sc,reverse=True)

def search(b,sd,dep,al,be,ply,npc):
 global ND
 ND+=1
 if ND>BUD:raise Abort
 if npc>=40:return 0
 key=None;ttm=None
 if dep>0:
  key=(bytes(b),sd,npc if npc>24 else 0)
  e=TT.get(key)
  if e:
   ttm=e[3]
   if e[0]>=dep:
    if e[2]==0:return e[1]
    if e[2]==1:al=max(al,e[1])
    else:be=min(be,e[1])
    if al>=be:return e[1]
 mvs,ic=gen(b,sd)
 if not mvs:return -100000+ply
 if dep<=0 and not ic:return ev(b) if sd==0 else -ev(b)
 order(b,mvs,ttm,sd)
 a0=al;bst=-10**9;bm=mvs[0]
 for m in mvs:
  tk,og=apply(b,m)
  v=-search(b,1-sd,dep-1,-be,-al,ply+1,0 if ic else npc+1)
  undo(b,m,tk,og)
  if v>bst:bst=v;bm=m
  if v>al:al=v
  if al>=be:
   if not ic:HIST[sd*1024+m[0]*32+m[-1]]+=dep*dep
   break
 if key and len(TT)<300000:
  TT[key]=(dep,bst,0 if a0<bst<be else 1 if bst>a0 else 2,bm)
 return bst

def root(b,sd,dep,npc,tm):
 mvs,ic=gen(b,sd)
 order(b,mvs,tm,sd)
 al=-10**9;bm=mvs[0]
 for m in mvs:
  tk,og=apply(b,m)
  v=-search(b,1-sd,dep-1,-10**9,-al,1,0 if ic else npc+1)
  undo(b,m,tk,og)
  if v>al:al=v;bm=m
 return bm

def best(b,sd,npc):
 mvs,_=gen(b,sd)
 if len(mvs)==1:return mvs[0]
 global ND,BUD
 n=32-b.count(0)
 BUD=15000 if n>12 else 23000 if n>6 else 38000
 ND=0;bm=mvs[0];dep=1
 while dep<=60:
  try:bm=root(b,sd,dep,npc,bm)
  except Abort:break
  dep+=1
 return bm

def post(p,bd):
 q=W.Request(U+p,data=json.dumps(bd).encode(),headers={"content-type":"application/json"})
 return json.loads(W.urlopen(q).read())

VL=dict(zip(".bBwW",range(5)))
while True:
 g=post("/game",{})
 if g.get("status")=="done":break
 while g.get("status")=="your_move":
  f=g["position"].split()
  b=[VL[c] for c in f[0]]
  mv=best(b,0 if f[1]=="b" else 1,int(f[2]))
  s="".join("abcdefgh"[F[i]]+str(R[i]+1) for i in mv)
  if s not in g["legal_moves"]:s=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":s})
