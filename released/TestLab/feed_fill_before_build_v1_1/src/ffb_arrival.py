"""The arithmetic of late: lag, cell, normal lag, new arrival. Arrays in, arrays out; no file and no clock."""
import numpy as np

NS_PER_MS = 1_000_000
HOUR_MS = 3_600_000
ENOUGH = 20                         # on-time rows a cell, or the whole stream, needs for a normal lag (ruling 3 point 1)
NO_LAG = np.iinfo(np.int64).min     # marks a row whose cell has no normal lag


def cells_of(e_ms, file_hour, day_ms):
    """The hour a row counts in: hour 23 of either day is its file and nothing else, the others go by the UTC hour of E."""
    if file_hour in (-1, 23):
        return np.full(len(e_ms), file_hour, dtype=np.int64)
    return np.clip((e_ms - day_ms) // HOUR_MS, 0, 22)


def filled_rows(recv_ns, t_ms):
    """Trades the fill added carry T as their arrival (ruling 1 point 2)."""
    return recv_ns == t_ms * NS_PER_MS


def middle(values):
    """The two middle values (twice the same one for an odd count)."""
    low, high = (len(values) - 1) // 2, len(values) // 2
    part = np.partition(values, (low, high))
    return int(part[low]), int(part[high])


def median_ns(values):
    """The median as a whole ns, rounded down."""
    return sum(middle(values)) // 2


def worst_and_median_ms(lag_ns):
    """(worst, median) in ms, or two None for a cell that holds filled rows only."""
    if not len(lag_ns):
        return None, None
    return int(lag_ns.max()) / NS_PER_MS, sum(middle(lag_ns)) / 2 / NS_PER_MS


def normal_lags(on_time):
    """{coin: normal lag in ns or None} from {coin: lags of its on-time rows in one cell}."""
    out, short = {}, [symbol for symbol, lags in on_time.items() if len(lags) < ENOUGH]
    everyone = np.concatenate(list(on_time.values())) if short else np.zeros(0, dtype=np.int64)
    pooled = median_ns(everyone) if len(everyone) >= ENOUGH else None
    for symbol, lags in on_time.items():
        out[symbol] = pooled if symbol in short else median_ns(lags)
    return out


def wanted_arrival(e_ms, recv_ns, late, normal_ns):
    """(wanted arrival, which rows have one other than their own): E plus the normal lag for a late row, never above its own."""
    go = late & (normal_ns != NO_LAG)
    return np.where(go, np.minimum(e_ms * NS_PER_MS + np.where(go, normal_ns, 0), recv_ns), recv_ns), go


def recorder_order(recv_ns, seq):
    """The order by arrival, then arrival_seq. The recorder's rows are nearly in order already, which a stable sort by arrival
    alone uses; both keys are sorted only when a tie stands the wrong way round."""
    order = np.argsort(recv_ns, kind="stable")
    recv, own = recv_ns[order], seq[order]
    if ((recv[1:] == recv[:-1]) & (own[1:] < own[:-1])).any():
        return np.lexsort((seq, recv_ns))
    return order


def settle(wanted_ns, recv_ns, seq):
    """New arrivals in the recorder's order: the largest wanted so far; 1 ns more where arrival_seq goes back at a tie,
    because every reader sorts by arrival_seq at equal arrival."""
    order = recorder_order(recv_ns, seq)
    top = np.maximum.accumulate(wanted_ns[order])
    own = seq[order]
    tie = np.concatenate([[False], top[1:] == top[:-1]])
    back = np.cumsum(tie & np.concatenate([[False], own[1:] < own[:-1]]))
    start = np.maximum.accumulate(np.where(tie, 0, np.arange(len(top))))
    new = np.empty_like(wanted_ns)
    new[order] = np.maximum.accumulate(top + back - back[start])
    return new


def order_holds(new_ns, recv_ns, seq):
    """True when no row comes later than it did and a reader's order (arrival, arrival_seq) is still the recorder's."""
    order = recorder_order(recv_ns, seq)
    step = np.diff(new_ns[order])
    turned = (step < 0) | ((step == 0) & (np.diff(seq[order]) < 0))
    return bool((new_ns <= recv_ns).all() and not turned.any())
