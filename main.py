import json,os,sys,urllib.request as U
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL unset")
F="abcdefgh"
def sq(i):return F[(i%4)*2+(i//4)%2]+str(i//4+1)
def idx(f,r):return r*4+(f-r%2)//2 if 0<=f<8 and 0<=r<8 and (f+r)%2==0 else -1
NB=[];JP=[];MB=[]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;n=[];j=[];m=[]
 for df,dr in ((-1,-1),(1,-1),(-1,1),(1,1)):
  a=idx(f+df,r+dr);n.append(a);j.append(idx(f+2*df,r+2*dr))
  if a>=0:m.append(a)
 NB.append(n);JP.append(j);MB.append(m)
DR=((0,1,2,3),(0,1),(),(2,3),(0,1,2,3))
def caps(b,i,p,path,out):
 s=1 if p>0 else -1;found=0
 for d in DR[p+2]:
  m=NB[i][d];t=JP[i][d]
  if m>=0 and t>=0 and b[m]*s<0 and b[t]==0:
   found=1;b2=b[:];b2[i]=0;b2[m]=0
   if abs(p)==1 and t//4==(7 if s>0 else 0):b2[t]=2*s;out.append((path+(t,),b2))
   else:b2[t]=p;caps(b2,t,p,path+(t,),out)
 if not found and len(path)>1:out.append((path,b))
def gen(b,s):
 cs=[];ms=[]
 for i in range(32):
  p=b[i]
  if p*s>0:
   f=0
   for d in DR[p+2]:
    m=NB[i][d];t=JP[i][d]
    if m>=0 and t>=0 and b[m]*s<0 and b[t]==0:f=1;caps(b,i,p,(i,),cs);break
   if not f and not cs:
    for d in DR[p+2]:
     t=NB[i][d]
     if t>=0 and b[t]==0:
      b2=b[:];b2[i]=0;b2[t]=2*s if abs(p)==1 and t//4==(7 if s>0 else 0) else p;ms.append(((i,t),b2))
 return cs or ms
VT=[0]*160;ADV=[0,0,2,4,7,11,16,0]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2
 for s in (1,-1):
  a=r if s>0 else 7-r;g=f if s>0 else 7-f
  VT[(s+2)*32+i]=100+ADV[a]+(3 if 2<=a<=5 and 2<=g<=5 else 0)-(1 if g in (0,7) else 0)+(8 if a==0 and g in (2,6) else 4 if a==0 and g==4 else 0)
  c=min(g,7-g)+min(a,7-a)
  VT[(2*s+2)*32+i]=130+3*c-6
def ev(b):
 v=0;mat=0;n=0
 for i,p in enumerate(b):
  if p:
   s=1 if p>0 else -1;n+=1
   v+=VT[(p+2)*32+i]*s;mat+=(100 if abs(p)==1 else 130)*s
 return v+mat*(24-n)//96
TT={};N=[0];BUD=6000;MATE=100000;KL=[[None,None] for _ in range(80)]
def search(b,s,d,al,be,ply,ext):
 N[0]+=1
 if N[0]>BUD:raise StopIteration
 key=(tuple(b),s)
 t=TT.get(key);bm=None
 if t and t[0]>=d:
  if t[2]==0:return t[1]
  if t[2]==1:al=max(al,t[1])
  else:be=min(be,t[1])
  if al>=be:return t[1]
 if t:bm=t[3]
 ms=gen(b,s)
 if not ms:return -MATE+ply
 if len(ms)==1 and d>0:return -search(ms[0][1],-s,d-1,-be,-al,ply+1,ext)
 if d<=0:
  cap=abs(ms[0][0][1]-ms[0][0][0])>5 or len(ms[0][0])>2
  if cap and ext<24:return search(b,s,1,al,be,ply,ext+1)
  return ev(b)*s
 def keyf(m):
  p=m[0];sc=0
  if p==bm:sc-=10000
  if len(p)>2 or abs(p[1]-p[0])>5:sc-=100*len(p)
  elif p in KL[ply]:sc-=500
  if abs(b[p[0]])==1 and p[-1]//4==(7 if s>0 else 0):sc-=50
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
