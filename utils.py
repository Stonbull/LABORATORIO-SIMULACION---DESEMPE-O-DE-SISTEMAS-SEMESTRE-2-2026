import numpy as np
from scipy import stats


def ci95(x):
    """Media e intervalo de confianza 95 % (t de Student) sobre réplicas."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    m = x.mean()
    h = stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n) if n > 1 else float("nan")
    return m, h
