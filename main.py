from json import load,dumps
from math import log,exp,isfinite
from os import environ,listdir,makedirs
from os.path import join
from statistics import median as M
def n(v):
 try:x=float(v)
 except:return 0.0
 return x if isfinite(x) else 0.0
def c(x,a,b):return max(a,min(b,x))
def s(p):
 r=[(b[1]-a[1])/(b[0]-a[0]) for a in p for b in p if b[0]>a[0]]
 return M(r) if len(p)>2 and r else 0.0
def d(g):
 v=g.get("daily_visits")
 return [n(x) for x in v] if isinstance(v,list) else []
def q(g):
 z=[(i,x) for i,x in enumerate(d(g)) if x>0]
 v=[x for i,x in z]
 o=sorted(v)[:-2] if len(v)>4 else v
 k=3*max(M(o),1) if o else 1e18
 w=[(i,min(x,k)) for i,x in z]
 e=s([(i,log(x+1)) for i,x in w])*c(.55+2.2*n(g.get("favorites"))/max(n(g.get("visits")),1)+.02*n(g.get("avg_session_min")),.35,1.25)
 if len(z)<=4:e=min(e,.05)
 e=c(e,-.06,.22)
 return n(g.get("visits"))+(M([x for i,x in w[-5:]]) if w else 0)*sum(exp(e*t*exp(-t/60)) for t in range(1,31))
def r(gs):
 e=[g for g in gs if n(g.get("visits"))>=25000]
 if not e:return False
 ss=[d(g) for g in e]
 a=s([(t,log(sum(x[t] for x in ss)+1)) for t in range(min(len(x) for x in ss))])
 return a<-.007 and M([s([(t,log(v+1)) for t,v in enumerate(x) if v>0]) for x in ss])<-.017
def f(o):
 gs=o.get("games") if isinstance(o,dict) else []
 gs=[g for g in gs if isinstance(g,dict) and g.get("id") is not None] if isinstance(gs,list) else []
 sc=sorted(((q(g),g["id"]) for g in gs if n(g.get("visits"))<25000),key=lambda x:(-x[0],x[1]))
 pk=[i for y,i in sc if y>=85000][:10]
 return [] if r(gs) and (not sc or sc[0][0]<170000) else pk
def main():
 i=environ.get("MAKEFUN_INPUT_DIR","/input");o=environ.get("MAKEFUN_OUTPUT_DIR","/output");makedirs(o,exist_ok=True)
 for fn in sorted(listdir(i)):
  if fn.endswith(".in"):
   with open(join(i,fn)) as h:x=load(h)
   with open(join(o,fn[:-3]+".out"),"w") as h:h.write(dumps({"ranked":f(x)},separators=(",",":"))+"\n")
if __name__=="__main__":main()
