"""L7 THEORY (BED, 15 Oct 2026, code c9; the owner 09:55 Berlin: 'Yes, do that': prove the implementation does what the CUSUM is supposed
to do, on planted series first): the textbook numbers a one-sided CUSUM must reproduce (Page 1954; Brook and Evans 1972).
THE RULE: S_0 = 0; S_n = max(0, S_(n-1) + X_n - k); ALARM at the first n with S_n > h (then S restarts at 0); X_n independent N(mu, 1)
(mu = 0: nothing changed; mu > 0: a drift of mu normal-sized steps per step).
ARL = the average number of steps to the alarm from S = 0 (the 'zero-state average run length'): with mu = 0 the average time between
false alarms, with mu > 0 the average delay to catch a drift that is there from the first step.
COMPUTED by the Brook-Evans Markov chain: S on [0, h] cut into N cells of width w = h / N, state 0 = the atom S = 0, state j = the cell
((j - 1) w, j w] represented by its middle (j - 0.5) w; L = (I - R)^-1 1, the ARL is L[0]. It converges as N grows (checked at
N = 500, 1,000, 2,000 by the step script); unit test 49 checks it against Montgomery's published table (two-sided k 0.5)."""
import math
import numpy as np

def _phi(x):
    x = np.asarray(x, float)
    return 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))

def t_cdf(t, nu):
    """c13: the Student t CDF without scipy for an EVEN number of degrees nu (the closed form: with x = t / sqrt(nu + t^2),
    F = 1/2 + (x / 2) x sum_(j = 0 .. nu/2 - 1) [(2j)! / (4^j (j!)^2)] (1 - x^2)^j); odd nu falls back to scipy."""
    t = np.asarray(t, float)
    if nu % 2:
        from scipy.stats import t as _t
        return _t.cdf(t, nu)
    x = t / np.sqrt(nu + t * t); s = np.zeros_like(x); c = 1.0
    for j in range(nu // 2):
        if j: c *= (2 * j - 1) / (2.0 * j)                                   # (2j)! / (4^j (j!)^2), built step by step
        s = s + c * (1.0 - x * x) ** j
    return 0.5 + 0.5 * x * s

def _cdf_x(x, mu, cap, dist):
    """P(X <= x) for X = mu + Z, Z standard normal (dist 'normal') or a Student t scaled to variance 1 (dist ('t', nu)); with cap c,
    X is held inside [-c, c] (an atom at each end)."""
    if dist == 'normal':
        F = _phi(np.asarray(x, float) - mu)
    else:
        nu = dist[1]; sc = math.sqrt((nu - 2.0) / nu)
        F = t_cdf((np.asarray(x, float) - mu) / sc, nu)
    if cap is not None:
        x = np.asarray(x, float); F = np.where(x >= cap, 1.0, np.where(x < -cap, 0.0, F))
    return F

def arl(k, h, mu=0.0, N=1000, cap=None, dist='normal'):
    """zero-state ARL of the one-sided upper CUSUM (alarm when S > h), X ~ N(mu, 1) (or a unit-variance t: dist ('t', nu)); c10:
    cap = the step held inside [-cap, cap] (FIX 1)."""
    w = h / N
    v = np.concatenate([[0.0], (np.arange(1, N + 1) - 0.5) * w])          # state values: the atom, then the cell middles
    edges = np.arange(0, N + 1) * w                                         # cell j = (edges[j-1], edges[j]]
    # from state value v_i: next S = v_i + X - k; P(next <= 0) -> state 0; P(edges[j-1] < next <= edges[j]) -> state j
    x = edges[None, :] + k - v[:, None]                                     # (N + 1) x (N + 1): the X thresholds
    F = _cdf_x(x, mu, cap, dist)
    R = np.empty((N + 1, N + 1))
    R[:, 0] = F[:, 0]
    R[:, 1:] = F[:, 1:] - F[:, :-1]
    L = np.linalg.solve(np.eye(N + 1) - R, np.ones(N + 1))
    return float(L[0])

def arl_two_sided(k, h, mu=0.0, N=1000, cap=None, dist='normal'):
    """the usual two-sided figure for a symmetric scheme: 1 / ARL = 1 / ARL_up + 1 / ARL_down (the textbook combination, Montgomery
    section 9.1); ARL_down with drift mu = ARL_up with drift -mu."""
    a = arl(k, h, mu, N, cap, dist); b = arl(k, h, -mu, N, cap, dist)
    return 1.0 / (1.0 / a + 1.0 / b)

def siegmund(k, h, mu=0.0):
    """Siegmund's approximation (a cross-check only): D = mu - k, b = h + 1.166; ARL = (exp(-2 D b) + 2 D b - 1) / (2 D^2), D = 0: b^2."""
    D = mu - k; b = h + 1.166
    return b * b if abs(D) < 1e-12 else (math.exp(-2 * D * b) + 2 * D * b - 1) / (2 * D * D)
