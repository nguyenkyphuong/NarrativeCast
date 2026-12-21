import duckdb,numpy as np,sys,warnings; warnings.filterwarnings('ignore')
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score as ari, average_precision_score as ap
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
G=int(sys.argv[1]); P='data/interim/s1_probe/'
q=duckdb.connect().execute(f"select t,hash(u) u from '{P}t/*.parquet' order by id").fetchnumpy(); t,u=q['t'],q['u']; E=np.load(P+'e2.npy'); E/=np.linalg.norm(E,axis=1,keepdims=True)
day=(t-1714521600)//86400; nz=lambda C:C/np.linalg.norm(C,axis=1,keepdims=True)
def run(seed):
  # persistent registry: initialise once on first 56 days, then slow centroid update with past data only
  C=nz(KMeans(G,n_init=3,random_state=seed).fit(E[day<56]).cluster_centers_); out=[]
  for T in range(56,day.max()+1-14,7):
    w=(day>=T-28)&(day<T); X=E[w]
    for _ in range(3):
      l=(X@C.T).argmax(1); M=np.stack([X[l==i].sum(0) if (l==i).any() else C[i] for i in range(G)]); n=np.bincount(l,minlength=G)[:,None]; C=nz(.5*C+.5*nz(M+1e-9)*(n>0)+.5*C*(n==0))
    out.append((T,C.copy()))
  return out
A,B=run(0),run(1); s=[]
for (T,C),(_,D) in zip(A[::4],B[::4]):
  w=(day>=T-28)&(day<T); s.append(ari((E[w]@C.T).argmax(1),(E[w]@D.T).argmax(1)))
wk=[ari((E[(day>=T-28)&(day<T)]@A[i][1].T).argmax(1),(E[(day>=T-28)&(day<T)]@A[i-1][1].T).argmax(1)) for i,(T,_) in enumerate(A) if i]
print('G',G,'ARI two seeds',round(np.mean(s),3),'week-to-week ARI same registry',round(np.mean(wk),3))
rows={(k,h):[] for k in(5,10) for h in(3,7,14)}
for T,C in A:
  def cnt(a,b):
    w=(day>=a)&(day<b); l=(E[w]@C.T).argmax(1); z=np.unique(np.c_[l.astype('u8'),u[w]],axis=0); return np.bincount(z[:,0].astype(int),minlength=G).astype(float)  # distinct authors
  c28,c7,c14=cnt(T-28,T),cnt(T-7,T),cnt(T-14,T); p=lambda c:(c+.5)/(c.sum()+.5*G); L=np.log(np.c_[p(c28),p(c7),p(c14),p(cnt(T-56,T-28))]); r28=(-c28).argsort().argsort()
  for (k,h),o in rows.items():
    f=cnt(T,T+h); rk=(-f).argsort(kind='stable').argsort(); top=(rk<k)&(f>=5); lift=p(f)/p(c28); c=r28>=k
    X=np.c_[L,L[:,1]-L[:,0],L[:,2]-L[:,0],L[:,0]-np.sort(L[:,0])[-k],L[:,1]-np.sort(L[:,1])[-k]]
    o.append(np.c_[np.full(G,T),top,top&(lift>=1.5),X][c])
for (k,h),o in rows.items():
  r=np.concatenate(o);T=r[:,0]
  s=f'K{k} h{h} n {len(r)}'
  for nm,j in(('top',1),('top&lift',2)):
    y=r[:,j].astype(int); te=T>=T.min()+140; pr=np.full(len(y),np.nan)
    for x in np.unique(T[te]):
      tr=T+h<=x
      if y[tr].sum()>2: pr[T==x]=make_pipeline(StandardScaler(),LogisticRegression(C=.3,max_iter=500)).fit(r[tr,3:],y[tr]).predict_proba(r[T==x,3:])[:,1]
    ok=te&np.isfinite(pr); s+=f' | {nm} pos {y.sum()} rate {y.mean():.3f}'+(f' AP lvl7 {ap(y[ok],r[ok,4]):.2f} LR {ap(y[ok],pr[ok]):.2f} (base {y[ok].mean():.3f})' if y[ok].sum()>3 else '')
  print(s)
