import duckdb,numpy as np,time,os,warnings; warnings.filterwarnings('ignore')
P='data/interim/s1_probe/'
d=duckdb.connect().execute(f"select id,t,x from '{P}t/*.parquet' order by id").fetchnumpy()
if not os.path.exists(P+'e2.npy'):
    from sentence_transformers import SentenceTransformer
    s=time.time(); m=SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2',device='mps'); m.half(); m.max_seq_length=160
    np.save(P+'e2.npy',m.encode([str(a) for a in d['x']],batch_size=256,normalize_embeddings=True).astype('f4')); print('embed s',round(time.time()-s))
E=np.load(P+'e2.npy'); E=E-0; E/=np.linalg.norm(E,axis=1,keepdims=True)
day=(d['t']-1714521600)//86400  # 2024-05-01
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score as ap, roc_auc_score as auc
for K in (40,80):
  R={h:[] for h in (3,7,14)}
  for T in range(56,day.max()+1-14,7):
    w=(day>=T-28)&(day<T); C=KMeans(K,n_init=1,random_state=0).fit(E[w]).cluster_centers_; C/=np.linalg.norm(C,axis=1,keepdims=True)
    a=(day>=T-56)&(day<T+14); l=(E[a]@C.T).argmax(1); N=np.zeros((K,70)); np.add.at(N,(l,day[a]-(T-56)),1)
    tot=N.sum(0); sh=lambda i,j:(N[:,i:j].sum(1)+.5)/(tot[i:j].sum()+.5*K)
    s28,s7,s3,p7,old=sh(28,56),sh(49,56),sh(53,56),sh(42,49),sh(0,28)
    e=E[a]; dd=day[a]; sem=[]
    for i in range(K):
      r=e[(l==i)&(dd<T)&(dd>=T-7)]; q=e[(l==i)&(dd<T-7)&(dd>=T-28)]
      if len(r)<2 or len(q)<2: sem.append([0,0,0]); continue
      m1,m0=r.mean(0),q.mean(0); sem.append([np.linalg.norm(m1),np.linalg.norm(m0),m1@m0/np.linalg.norm(m1)/np.linalg.norm(m0)])
    top=max(5,K//8); tau=np.sort(s28)[-top]; cand=s7<tau
    for h in R:
      f=sh(56,56+h); n=N[:,56:56+h].sum(1)
      y=(f>=tau)&(f>=1.5*s28)
      R[h].append(np.c_[np.full(K,T),y,s28,s7,s3,p7,old,np.array(sem)][cand])
  for h,r in R.items():
    r=np.concatenate(r); T,y=r[:,0],r[:,1].astype(int); L=np.log(r[:,2:7]); mom=L[:,1]-L[:,0]
    Xt=np.c_[L,mom,L[:,2]-L[:,1],L[:,1]-L[:,3]]; Xs=np.c_[Xt,r[:,7:]]; te=T>=T.min()+20*7; pr={}
    for nm,X in (('LR_time',Xt),('LR_time+sem',Xs)):
      p=np.full(len(y),np.nan)
      for t in np.unique(T[te]):
        tr=T<=t-h; tr&=T+h<=t
        if y[tr].sum()<3: continue
        p[T==t]=make_pipeline(StandardScaler(),LogisticRegression(C=.3,max_iter=500)).fit(X[tr],y[tr]).predict_proba(X[T==t])[:,1]
      pr[nm]=p
    ok=te&np.isfinite(pr['LR_time']); q={'level7':L[:,1],'level28':L[:,0],'momentum':mom,**pr}
    print('K',K,'h',h,'n',len(y),'pos',y.sum(),'rate',round(y.mean(),3),'| test pos',y[ok].sum(),'base',round(y[ok].mean(),3),{k:(round(ap(y[ok],v[ok]),3),round(auc(y[ok],v[ok]),3)) for k,v in q.items()} if y[ok].sum() else '',flush=True)
