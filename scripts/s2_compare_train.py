"""Bản lưu của việc đã chạy trên Colab để so các mô hình lọc chủ đề (S2, 23/12/2026).

Huấn luyện từng mô hình qua 7 kỳ bằng đúng `fine_tune`, `split_labels` trong src/, rồi chấm mọi nhãn
của quá khứ được giữ lại và của kỳ kế tiếp. Điểm được gộp vào data/interim/topic_compare/scores.parquet,
đọc bởi `narrativecast.data.topic_compare`. TF-IDF dùng lớp `Tfidf` trong src/narrativecast/data/topic.py.
Đầu vào /content/lab2.parquet: nhãn ghép văn bản, id thay bằng số thứ tự dòng.
"""
import sys,time,shutil,yaml,numpy as np,polars as pl,torch,gc
sys.path.insert(0,'/content/src')
from narrativecast.data import topic as T
C={'small':dict(base='sentence-transformers/all-MiniLM-L6-v2',revision='1110a243fdf4706b3f48f1d95db1a4f5529b4d41',max_length=256,epochs=3,lr=1e-4,update_lr=5e-5),
'big':dict(base='sentence-transformers/all-distilroberta-v1',revision='842eaed40bee4d61673a81c92d5689a8fed7a09f',max_length=192,epochs=2,lr=5e-5,update_lr=5e-5),
'deberta':dict(base='microsoft/deberta-v3-base',revision='8ccc9b6f36199bec6961081d44eb72fb3f7353f3',max_length=256,epochs=2,lr=3e-5,update_lr=2e-5),
'mpnet':dict(base='sentence-transformers/all-mpnet-base-v2',revision='e8c3b32edf5434bc2275fc9bab85f82640a19130',max_length=256,epochs=2,lr=3e-5,update_lr=2e-5),
'robertal':dict(base='FacebookAI/roberta-large',revision='722cf37b1afa9454edce342e7895e588b6ff1d59',max_length=256,epochs=2,lr=1.5e-5,update_lr=1e-5),
'debertal':dict(base='microsoft/deberta-v3-large',revision='64a8c8eab3e352a784c658aef62be1662607476f',max_length=256,epochs=2,lr=1.5e-5,update_lr=1e-5)}
d=pl.read_parquet('/content/lab2.parquet'); starts=d['s0'][0],*yaml.safe_load(open('/content/starts.yml')); res=[]
class Lean:  # DeBERTa-large hết bộ nhớ ở lô 32 trên GPU 22 GB: tính lại kích hoạt khi lan truyền ngược, kết quả không đổi
    @staticmethod
    def from_pretrained(*a,**k):
        m=AUTO.from_pretrained(*a,**k); m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False}); return m
AUTO=T.AutoModelForSequenceClassification
MODELS=open('/content/models3').read().split()
from huggingface_hub import snapshot_download
def local(n,sp):
    if 'deberta' not in n: return sp
    p=snapshot_download(sp['base'],revision=sp['revision'],allow_patterns=['config.json','pytorch_model.bin']); o=f'/content/base/{n}'; shutil.copytree(p,o,dirs_exist_ok=True)
    for f in ('tokenizer.json','tokenizer_config.json'): shutil.copy(f'/content/{f}',o)
    return sp|dict(base=o)
for n in MODELS:
    try:
        T.AutoModelForSequenceClassification=Lean if n=='debertal' else AUTO
        prev=None; sp=local(n,C[n])|dict(batch_size=32,update_epochs=2); res=[]
        for i in range(len(starts)-1):
            t=time.time(); tr,_=T.split_labels(d,starts[i+1],starts[i],2,42); m,tk=T.fine_tune(tr.with_columns(id=pl.col('row')),sp,42,prev)
            out=f'/content/m/{n}/{i}'; m.save_pretrained(out); tk.save_pretrained(out); prev=out
            end=starts[i+2] if i+2<len(starts) else 2**40
            te=d.filter((pl.col('t')<end)&((pl.col('t')>=starts[i+1])|(pl.col('root')%4==0)))
            p=T.predict(m.half(),tk,te,sp['max_length']); res.append(te.select('row').with_columns(model=pl.lit(n),k=pl.lit(i),s=pl.Series(p.astype(float)))); pl.concat(res).write_parquet('/content/tmp.parquet'); shutil.move('/content/tmp.parquet',f'/content/res_{n}.parquet')
            print(n,i,len(tr),len(te),'finite',bool(np.isfinite(p).all()),round(time.time()-t),'giay',flush=True); del m; gc.collect(); torch.cuda.empty_cache()
    except Exception as e: print('LOI',n,repr(e)[:600],flush=True); gc.collect(); torch.cuda.empty_cache()
print('HET',flush=True)
