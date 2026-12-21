import duckdb,numpy as np,sys,warnings; warnings.filterwarnings('ignore')
from scipy.stats import binom,betabinom
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score as ari, average_precision_score as ap
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
K=int(sys.argv[1]); P='data/interim/s1_probe/'
t=duckdb.connect().execute(f"select t from '{P}t/*.parquet' order by id").fetchnumpy()['t']; E=np.load(P+'e2.npy'); E/=np.linalg.norm(E,axis=1,keepdims=True)
day=(t-1714521600)//86400; R={h:[] for h in(3,7,14)}; st=[]; null={h:[0,0] for h in R}; rng=np.random.default_rng(0)
for T in range(56,day.max()+1-14,7):
  w=(day>=T-28)&(day<T); km=KMeans(K,n_init=1,random_state=0).fit(E[w]); C=km.cluster_centers_; C/=np.linalg.norm(C,axis=1,keepdims=True)
  if T%28==0: st.append(ari(km.labels_,KMeans(K,n_init=1,random_state=1).fit(E[w]).labels_))
  a=(day>=T-56)&(day<T+14); l=(E[a]@C.T).argmax(1); N=np.zeros((K,70)); np.add.at(N,(l,day[a]-(T-56)),1); tot=N.sum(0)
  sh=lambda i,j:(N[:,i:j].sum(1)+.5)/(tot[i:j].sum()+.5*K)
  s28,s7,s3,p7,old=sh(28,56),sh(49,56),sh(53,56),sh(42,49),sh(0,28); tau=np.sort(s28)[-max(5,K//8)]; c=s7<tau
  for h in R:
    n=N[:,56:56+h].sum(1); M=tot[56:56+h].sum(); f=n/M; thr=np.maximum(tau,1.5*s28)
    loose=f>=thr; strict=loose&(n>=5)&(binom.sf(n-1,int(M),s28)<.05)
    m=rng.binomial(int(M),np.minimum(s28/s28.sum(),1),(200,K)); null[h][0]+=((m/M>=thr)&(m>=5)&(binom.sf(m-1,int(M),s28)<.05))[:,c].mean(0).sum(); null[h][1]+=strict[c].sum()
    k=28*3; x=N[:,42:56].sum(1); A=x+60*s28; B=tot[42:56].sum()+60-A; pg=betabinom.sf(np.ceil(np.maximum(thr*M,5))-1,int(M),A,B)
    L=np.log(np.c_[s28,s7,s3,p7,old]); X=np.c_[L,L[:,1]-L[:,0],L[:,2]-L[:,1],np.log(thr/s28)]
    R[h].append(np.c_[np.full(K,T),loose,strict,pg,X][c])
print('K',K,'ARI seed',round(np.mean(st),3),'docs/cluster/28d',round(w.sum()/K))
for h,r in R.items():
  r=np.concatenate(r);T,y=r[:,0],r[:,2].astype(int); te=T>=T.min()+140; p=np.full(len(y),np.nan)
  for q in np.unique(T[te]):
    tr=T+h<=q
    if y[tr].sum()>2: p[T==q]=make_pipeline(StandardScaler(),LogisticRegression(C=.3,max_iter=500)).fit(r[tr,4:],y[tr]).predict_proba(r[T==q,4:])[:,1]
  ok=te&np.isfinite(p)
  print(f'h{h} loose {int(r[:,1].sum())} strict {y.sum()} rate {y.mean():.3f} expected-under-constant-share {null[h][0]:.1f} | test pos {y[ok].sum()} base {y[ok].mean():.3f} AP level {ap(y[ok],r[ok,4]):.3f} betabin {ap(y[ok],r[ok,3]):.3f} LR {ap(y[ok],p[ok]):.3f}')
