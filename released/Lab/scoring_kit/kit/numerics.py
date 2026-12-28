"""Local copies of the Newton calibration and fractional-tie ranking used by V1."""
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit


def prior_platt(z, y):
    """Fit two-class, nonconstant prior logits under the offer score standard."""
    positive = z[y == 1]
    negative = z[y == 0]
    if positive.min() < negative.max() and negative.min() < positive.max():
        return platt_newton(z, y)

    # For a fixed slope the unpenalised intercept matches the mean fitted
    # probability to the observed rate. The profiled slope derivative is
    # strictly increasing because the slope carries a positive L2 penalty.
    penalty = 1e-4
    prior = y.mean()
    base = logit(prior)

    def intercept(slope):
        offsets = slope * z
        return brentq(lambda a: expit(a + offsets).mean() - prior,
                      base - offsets.max() - 1, base - offsets.min() + 1)

    def gradient(slope):
        residual = expit(intercept(slope) + slope * z) - y
        return np.mean(z * residual) + penalty * slope

    # The data term in the mean slope gradient is bounded by mean(abs(z)).
    bound = 1 + np.mean(np.abs(z)) / penalty
    slope = brentq(gradient, -bound, bound)
    return intercept(slope), slope


def platt_newton(z, y, w=None, maxit=200):
    """unpenalised logistic y ~ a + b z by Newton steps with step halving on the log-likelihood; converged when the largest step < 1e-10."""
    X = np.column_stack([np.ones(len(z)), z]); w = np.ones(len(z)) if w is None else np.asarray(w, float)
    ybar = float((w * y).sum() / w.sum()); ybar = min(max(ybar, 1e-6), 1 - 1e-6); b = np.array([np.log(ybar / (1 - ybar)), 0.0])
    def nll(b_):
        e = X @ b_; return float((w * (np.logaddexp(0, e) - y * e)).sum())
    f = nll(b)
    for _ in range(maxit):
        p = 1 / (1 + np.exp(-(X @ b))); g = X.T @ (w * (y - p)); H = (X * (w * p * (1 - p))[:, None]).T @ X
        st = np.linalg.solve(H + 1e-12 * np.eye(2), g); t = 1.0
        while True:
            fn = nll(b + t * st)
            if fn <= f + 1e-12 * abs(f) or t < 1e-8: break
            t /= 2
        b = b + t * st; f = fn
        if np.max(np.abs(t * st)) < 1e-10: return b
    raise ValueError("Newton calibration did not converge")


def skip_share(c, qs):
    """fractional-tie count cut of one group: (n, len(qs)) skip fractions (keep_judge_v0_1.skip_group tie='share')."""
    c = np.asarray(c, float); n = len(c); out = np.zeros((n, len(qs)))
    if n == 0: return out
    order = np.argsort(c, kind='stable'); s = c[order]; _, start, cnt = np.unique(s, return_index=True, return_counts=True)
    for j, q in enumerate(qs):
        f = np.clip(q * n - start, 0, cnt) / cnt; out[order, j] = np.repeat(f, cnt)
    return out


def skips_by_month(ch, month, qs):
    S = np.zeros((len(ch), len(qs)))
    for m in np.unique(month):
        ix = np.where(month == m)[0]; S[ix] = skip_share(ch[ix], qs)
    return S


