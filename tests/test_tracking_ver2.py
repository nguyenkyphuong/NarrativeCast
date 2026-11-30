"""CPU synthetic smoke tests. Run from project root: python -m pytest tests/test_tracking_ver2.py -q"""
import numpy as np
import pandas as pd
from src.tracking.build_assignments_ver2 import build_temporal_assignments_ver2, replay_from_local
from src.narrative.semantic_scoring_ver2 import generate_candidates, compute_features

def fixture():
    ids = np.array(["a", "b", "c", "d", "e"])
    weeks = pd.to_datetime(["2014-01-06", "2014-01-13", "2014-01-13", "2014-01-27", "2014-01-27"], utc=True)
    posts = pd.DataFrame({"post_id": ids, "window_start": weeks, "window_end": weeks + pd.Timedelta(days=7)})
    x = np.zeros((5,384), dtype=np.float32)
    x[:4,0] = 1
    x[4,1] = 1
    return posts, x, ids

def test_replay_and_prefix():
    p,x,ids = fixture()
    a, obs, life, reg = build_temporal_assignments_ver2(p,x,ids,"V1")
    assert a.narrative_id.tolist() == [0,0,0,0,1]
    assert a.confirmed_narrative_id.tolist() == [-1,0,0,0,-1]
    assert "REAPPEARANCE" in obs.event.tolist()
    prefix = replay_from_local(p,x,ids,a.local_cluster_id.to_numpy(),"V1",stop_before=p.window_start.iloc[3])
    assert prefix[0].tolist() == [0,0,0,-1,-1]
    assert prefix[1].tolist() == [-1,0,0,-1,-1]

def test_hybrid():
    p,x,ids = fixture()
    scores = generate_candidates(p,x)
    for c in ["sts_ab","sts_ba","entailment_ab","entailment_ba"]: scores[c]=1.0
    for c in ["contradiction_ab","contradiction_ba","neutral_ab","neutral_ba"]: scores[c]=0.0
    a, *_ = build_temporal_assignments_ver2(p,x,ids,"V2",compute_features(scores))
    assert a.narrative_id.tolist() == [0,0,0,0,1]
