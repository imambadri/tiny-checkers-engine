import json,os,sys,urllib.request as U
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL unset")
F="abcdefgh"
# squares 0..31: rank r=i//4 (0=rank1), file f=(i%4)*2+r%2. pieces: 1/2 black man/king, -1/-2 white
def sq(i):return F[(i%4)*2+(i//4)%2]+str(i//4+1)
def idx(f,r):return r*4+(f-r%2)//2 if 0<=f<8 and 0<=r<8 and (f+r)%2==0 else -1
NB=[];JP=[]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;n=[];j=[]
 for df,dr in ((-1,-1),(1,-1),(-1,1),(1,1)):
  n.append(idx(f+df,r+dr));j.append(idx(f+2*df,r+2*dr))
 NB.append(n);JP.append(j)
FAR={1:7,-1:0}
DIRS={1:(2,3),-1:(0,1),2:(0,1,2,3),-2:(0,1,2,3)}
def dirs(p):return DIRS[p]
def caps(b,i,p,path,out):
 s=1 if p>0 else -1;found=0
 for d in dirs(p):
  m=NB[i][d];t=JP[i][d]
  if m>=0 and t>=0 and b[m]*s<0 and b[t]==0:
   found=1;b2=b[:];b2[i]=0;b2[m]=0
   if abs(p)==1 and t//4==FAR[s]:b2[t]=2*s;out.append((path+(t,),b2))
   else:b2[t]=p;caps(b2,t,p,path+(t,),out)
 if not found and len(path)>1:out.append((path,b))
def gen(b,s):
 cs=[];ms=[]
 for i in range(32):
  p=b[i]
  if p*s>0:
   caps(b,i,p,(i,),cs)
   if not cs:
    for d in dirs(p):
     t=NB[i][d]
     if t>=0 and b[t]==0:
      b2=b[:];b2[i]=0;b2[t]=2*s if abs(p)==1 and t//4==FAR[s] else p;ms.append(((i,t),b2))
 return cs or ms
VT=[0]*160
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;c=3-abs(f-3.5)//1
 for s in (1,-1):
  a=r if s>0 else 7-r
  VT[(s+2)*32+i]=100+a*6+(4 if f in (2,3,4,5) else 0)+(3 if a==0 else 0)+(10 if a==6 else 0)
  VT[(2*s+2)*32+i]=300+c
def ev(b):
 v=0;mat=0;n=0
 for i,p in enumerate(b):
  if p:
   s=1 if p>0 else -1;n+=1
   val=VT[(p+2)*32+i]
   for d in dirs(p):
    t=NB[i][d]
    if t>=0 and b[t]==0:val+=1
   v+=val*s;mat+=(100 if abs(p)==1 else 300)*s
 return v+mat*(24-n)//40
TT={};N=[0];BUD=7000;MATE=100000;KL=[[None,None] for _ in range(80)]
def search(b,s,d,al,be,ply,ext):
 N[0]+=1
 if N[0]>BUD:raise StopIteration
 ms=gen(b,s)
 if not ms:return -MATE+ply
 if len(ms)==1 and d>0:return -search(ms[0][1],-s,d-1,-be,-al,ply+1,ext)
 if d<=0:
  cap=abs(ms[0][0][1]-ms[0][0][0])>5 or len(ms[0][0])>2
  if cap and ext<24:return search(b,s,1,al,be,ply,ext+1)
  return ev(b)*s
 key=(tuple(b),s)
 t=TT.get(key);bm=None
 if t and t[0]>=d:
  if t[2]==0:return t[1]
  if t[2]==1:al=max(al,t[1])
  else:be=min(be,t[1])
  if al>=be:return t[1]
 if t:bm=t[3]
 def keyf(m):
  p=m[0];sc=0
  if p==bm:sc-=10000
  if len(p)>2 or abs(p[1]-p[0])>5:sc-=100*len(p)
  elif p in KL[ply]:sc-=500
  if abs(b[p[0]])==1 and p[-1]//4==FAR[s]:sc-=50
  return sc
 ms.sort(key=keyf)
 best=-MATE-1;ba=al;bestm=ms[0][0]
 for p,b2 in ms:
  v=-search(b2,-s,d-1,-be,-al,ply+1,ext)
  if v>best:best=v;bestm=p
  if v>al:al=v
  if al>=be:
   if len(p)==2 and abs(p[1]-p[0])<=5 and KL[ply][0]!=p:KL[ply][1]=KL[ply][0];KL[ply][0]=p
   break
 fl=2 if best<=ba else 1 if best>=be else 0
 TT[key]=(d,best,fl,bestm)
 return best
def choose(pos,legal):
 if len(legal)==1:return legal[0]
 s=1 if pos.split()[1]=="b" else -1
 mp={".":0,"b":1,"B":2,"w":-1,"W":-2}
 b=[mp[c] for c in pos.split()[0]]
 root={}
 for p,b2 in gen(b,s):root["".join(sq(x) for x in p)]=(p,b2)
 cand=[(m,root[m]) for m in legal if m in root]
 if not cand:return legal[0]
 best=cand[0][0];TT.clear()
 for d in range(1,30):
  N[0]=0;cur=None;bv=-MATE-1;al=-MATE-1
  try:
   for m,(p,b2) in cand:
    v=-search(b2,-s,d-1,-MATE-1,-al,1,0)
    if v>bv:bv=v;cur=m
    if v>al:al=v
   best=cur
   cand.sort(key=lambda x:0 if x[0]==best else 1)
   if bv>MATE-1000:break
  except StopIteration:break
 return best
def post(p,body):
 r=U.Request(E+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with U.urlopen(r) as x:return json.load(x)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
