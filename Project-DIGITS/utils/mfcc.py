import numpy as np


def cms(X):
    means = np.mean(X,1)
    return (X.T - means.T).T


def cmvn(X):
    means = np.mean(X,1)
    stdevs = np.std(X,1)
    return ((X.T - means)/stdevs).T
