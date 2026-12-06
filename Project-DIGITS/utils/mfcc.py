from pathlib import Path
import numpy as np
import librosa

def cms(X):
    means = np.mean(X,1)
    return (X.T - means.T).T


def cmvn(X,eps:float = 1e-6):
    means = np.mean(X,1)
    stdevs = np.maximum(np.std(X,1),eps)
    return ((X.T - means)/stdevs).T

def extract_eval_features(folder,deltas:bool = False,is_cmvn:bool = False):
    feats = {}
    for wav_path in sorted(Path(folder).rglob("*.wav")):
        y, sr = librosa.load(wav_path, sr=16000)
        mf = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        if deltas:
            mf = append_deltas(mf)
        
        feats[wav_path.name.lower()] = mf
        if is_cmvn:
            feats[wav_path.name.lower()] = cmvn(mf)
        
    return feats

def append_deltas(mfcc:np.ndarray):
    mfcc_delta = librosa.feature.delta(mfcc)
    mfcc_delta2 = librosa.feature.delta(mfcc, order=2)
    return np.vstack([mfcc, mfcc_delta, mfcc_delta2])