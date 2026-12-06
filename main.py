# Tiny Checkers: English draughts, iterative-deepening alpha-beta, fixed
# node budget (never a clock, no randomness: deterministic).
import json,os,sys,urllib.request as U
HB=28000;INF=10**9;nd=0;TT={}
def rc(i):
 r,k=divmod(i,4);return r,2*k+r%2
def ix(r,c):
 return r*4+c//2 if 0<=r<8 and 0<=c<8 else -1
D4=((-1,-1),(-1,1),(1,-1),(1,1));JP=[];SP=[];RC=[];TR=[]
for i in range(32):
 r,c=rc(i);RC.append((r,c));jp=[];sp=[]
 for x,y in D4:
  sp.append(ix(r+x,c+y));jp.append((ix(r+x,c+y),ix(r+2*x,c+2*y)))
 JP.append(jp);SP.append(sp)
 TR.append([j for j in range(32)if rc(j)[0]!=r and abs(rc(j)[1]-c)<=abs(rc(j)[0]-r)])
def di(p):
 return(0,1)if p=='w' else(2,3)if p=='b' else(0,1,2,3)
def ch(b,i,pt):
 p=b[i];o=[]
 for d in di(p):
  j,k=JP[i][d]
  if j<0 or k<0 or b[k]!='.':continue
  q=b[j]
  if q=='.' or q.lower()==p.lower():continue
  n=b[:];n[i]=n[j]='.'
  g=p=='w' and k<4 or p=='b' and k>27
  n[k]=p.upper() if g else p
  if g:o.append(pt+[k])
  else:
   s=ch(n,k,pt+[k]);o+=s or [pt+[k]]
 return o
def mv(b,t):
 o=[]
 for i,p in enumerate(b):
  if p!='.' and p.lower()==t:o+=[(i,)+tuple(s) for s in ch(b,i,[])]
 if o:return o
 for i,p in enumerate(b):
  if p=='.' or p.lower()!=t:continue
  for d in di(p):
   k=SP[i][d]
   if k>=0 and b[k]=='.':o.append((i,k))
 return o
def ap(b,m):
 b=b[:];p=b[m[0]];b[m[0]]='.'
 for a,z in zip(m,m[1:]):
  for j,k in JP[a]:
   if k==z:b[j]='.'
 l=m[-1];b[l]=p.upper() if p=='w' and l<4 or p=='b' and l>27 else p
 return b
def ev(b):
 s=0;mw=mb=0
 for i,p in enumerate(b):
  if p=='.':continue
  r,c=RC[i];t=p.lower();a=r if t=='b' else 7-r;mo=0
  for d in di(p):
   x=SP[i][d];j,k=JP[i][d]
   if x>=0 and b[x]=='.' or k>=0 and b[k]=='.' and b[j]!='.' and b[j].lower()!=t:mo=1;break
  if p.isupper():v=300+(4 if 2<c<5 else 0)
  else:
   v=100+a*5+(7 if a==0 else 0)+(4 if c in(3,4)else 2 if c in(2,5)else-2 if c in(0,7)else 0)
   if a>3 and all(b[j].lower()!=('w' if t=='b' else'b')for j in TR[i]if(RC[j][0]-r)*(1 if t=='b' else-1)>0):v+=16
  if t=='w':s+=v;mw+=mo
  else:s-=v;mb+=mo
 return s+3*(mw-mb)
def ng(b,t,d,a,be):
 global nd;nd+=1
 if nd>HB:raise Exception
 ms=mv(b,t)
 if not ms:return -9999-d
 if d==0:
  r,c=rc(ms[0][0]);R,C=rc(ms[0][1])
  if abs(R-r)!=2:return ev(b)*(1 if t=='w' else -1)+3*len(ms)
  d=1
 key=(''.join(b),t,d);h=TT.get(key)
 if h:
  v,f,tm=h
  if f==0:return v
  if f==1:a=max(a,v)
  else:be=min(be,v)
  if a>=be:return v
 o='b' if t=='w' else 'w';bs=-INF;a0=a;bm=None
 ms.sort(key=len,reverse=True)
 if h and h[2] in ms:ms.remove(h[2]);ms.insert(0,h[2])
 for m in ms:
  v=-ng(ap(b,m),o,d-1,-be,-a)
  if v>bs:bs,bm=v,m
  a=max(a,bs)
  if a>=be:break
 TT[key]=(bs,0 if a0<bs<be else 1 if bs>=be else 2,bm)
 return bs
def fs(s):
 return tuple(ix(int(s[i+1])-1,ord(s[i])-97)for i in range(0,len(s),2))
def choose(pos,legal):
 global nd,TT;nd=0;TT={}
 if len(legal)==1:return legal[0]
 f=pos.split();b=list(f[0]);t=f[1];o='b' if t=='w' else 'w'
 ms=[fs(s)for s in legal];best=legal[0];d=5
 while d<=10:
  try:
   pm=None;pv=-INF;a=-INF
   for i in sorted(range(len(ms)),key=lambda i:legal[i]!=best):
    v=-ng(ap(b,ms[i]),o,d-1,-INF,-a if a>-INF else INF)
    if v>pv:pm,pv=legal[i],v
    a=max(a,pv)
  except Exception:break
  best=pm
  if nd>11000:break
  d+=1
 return best
# Env adapter (kit protocol): POST /game {} serves the game in play,
# POST /move {game, move} plays a move; status "done" ends the loop.
E=os.environ.get("MAKEFUN_ENV_URL")or sys.exit("MAKEFUN_ENV_URL unset")
def P(path,body):
 q=U.Request(E+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with U.urlopen(q)as r:return json.load(r)
while True:
 g=P("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=P("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
