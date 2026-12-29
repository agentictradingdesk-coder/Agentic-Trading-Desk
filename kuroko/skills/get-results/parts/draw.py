"""The pictures: everything is made of dots, blue for money that comes in and red for money that goes out. One dot is always the same amount."""
import html
import math

BLUE, RED, INK, SOFT = "#1d56e0", "#d63a2f", "#111214", "#9a958a"
W = 360


def esc(s):
    return html.escape(str(s), quote=True)


def svg(w, h, body, label, cls=""):
    return f'<svg viewBox="0 0 {w} {h:.0f}" role="img" aria-label="{esc(label)}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{body}</svg>'


def text(x, y, s, size=12, fill=INK, anchor="start", bold=False):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{" font-weight=600" if bold else ""}>{esc(s)}</text>'


def dot(x, y, r, fill, tip="", more=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"{f" data-t={chr(34)}{esc(tip)}{chr(34)}" if tip else ""}{more}/>'


def unit(biggest, most):
    """what one dot stands for: a round amount, so that the longest bar has not more than so many dots"""
    if biggest <= 0:
        return 1.0
    raw = biggest / most
    ten = 10 ** math.floor(math.log10(raw))
    return next(k * ten for k in (1, 2, 2.5, 5, 10) if k * ten >= raw)


def field(x, y, k, across, step, r, fill, up=False):
    """k dots, row by row"""
    return "".join(dot(x + (i % across) * step, y - (i // across) * step if up else y + (i // across) * step, r, fill) for i in range(k))


def bars(rows, say, label, high=3, note=True):
    """rows: [(name, amount, words for the amount, colour or None)]. Lying bars, three dots high"""
    step, across = 8, (W - 4) // 8
    one = unit(max(abs(v) for _, v, _, _ in rows), across * high)
    y, out = 14, ""
    for name, v, words, colour in rows:
        k = max(1 if v else 0, round(abs(v) / one))
        fill = colour or (BLUE if v > 0 else RED)
        out += text(1, y, name, 13) + text(W - 1, y, words, 13, INK, "end", True)
        out += "".join(dot(4 + (i // high) * step, y + 13 + (i % high) * step, 3, fill) for i in range(k))
        y += 13 + high * step + 20
    if note:
        out += text(1, y - 8, f"One dot is {say(one)}", 11, SOFT)
    return svg(W, y if note else y - 18, out, label)


def columns(cols, say, label, band=(), top="", every=1):
    """cols: [(name, amount, tip)]. Standing bars, up is money that came in and down is money that went out. band: which ones are meant"""
    n = len(cols)
    wide = (W - 2) / n
    across = max(1, min(6, int(wide // 7.4)))
    step = min(7.4, wide / max(across, 1))
    r = min(3.0, step * 0.4)
    ups, downs = max([v for _, v, _ in cols] + [0]), max([-v for _, v, _ in cols] + [0])
    rows_high = 13
    one = unit(max(ups, downs), across * rows_high)
    hi, lo = math.ceil(ups / one / across), math.ceil(downs / one / across)
    y0 = 24 + hi * step + (4 if hi else 0)
    bottom = y0 + lo * step + (6 if lo else 2)
    out = ""
    if band:
        a, runs = sorted(band), []
        for i in a:
            if runs and runs[-1][1] == i - 1:
                runs[-1][1] = i
            else:
                runs.append([i, i])
        out += "".join(f'<rect x="{1 + i * wide:.1f}" y="16" width="{(j - i + 1) * wide:.1f}" height="{bottom - 8:.1f}" rx="6" fill="#efe6d1"/>' for i, j in runs)
        i, j = max(runs, key=lambda q: q[1] - q[0])
        mid = 1 + (i + j + 1) * wide / 2
        out += text(min(max(mid, 4 + 3.2 * len(top)), W - 4 - 3.2 * len(top)), 11, top, 12, INK, "middle", True)
    out += f'<line x1="0" x2="{W}" y1="{y0:.1f}" y2="{y0:.1f}" stroke="#111214" stroke-width="1"/>'
    for i, (name, v, tip) in enumerate(cols):
        k = max(1 if v else 0, round(abs(v) / one))
        x = 1 + i * wide + (wide - (across - 1) * step) / 2
        y = y0 - 5 if v > 0 else y0 + 5
        out += field(x, y, k, across, step, r, BLUE if v > 0 else RED, up=v > 0)
        out += f'<rect x="{1 + i * wide:.1f}" y="16" width="{wide:.1f}" height="{bottom:.1f}" fill="transparent" data-t="{esc(tip)}"/>'
        if i % every == 0:
            out += text(1 + i * wide + wide / 2, bottom + 18, name, 11 if n > 7 else 12, INK, "middle")
    return svg(W, bottom + 42, out + text(1, bottom + 38, f"One dot is {say(one)}", 11, SOFT), label)


def pile(values, marks, say, label, left="", right="", mark_words="", one="trade", more=""):
    """every value is a dot, put on a line from the worst to the best. marks: which ones are big and red"""
    n = len(values)
    each = max(1, math.ceil(n / 420))
    far = max(abs(v) for v in values) or 1
    step, r = 6.4, 2.5
    bins = int((W - 8) / step) | 1
    piles = {}
    for i, v in enumerate(values):
        piles.setdefault(round((v / far + 1) / 2 * (bins - 1)), []).append(i)
    high = max(len(p) / each for p in piles.values())
    tall = min(high, 22)
    y0, out = 16 + tall * step, ""
    for b, p in sorted(piles.items()):
        big = [i for i in p if i in marks]
        small = [i for i in p if i not in marks]
        k = math.ceil(len(small) / each)
        k = max(1, round(k * tall / high)) if small else 0
        x = 4 + b * step
        for j in range(len(big)):
            out += dot(x, y0 - 5 - j * 9, 4.2, RED, say(values[big[j]]))
        v = (b / (bins - 1) * 2 - 1) * far
        out += "".join(dot(x, y0 - 5 - len(big) * 9 - j * step, r, BLUE if v > 0 else "#e59a93") for j in range(k))
    out += f'<line x1="0" x2="{W}" y1="{y0 + 1:.1f}" y2="{y0 + 1:.1f}" stroke="#111214"/>'
    out += text(1, y0 + 17, left or say(-far), 11.5) + text(W - 1, y0 + 17, right or say(far), 11.5, INK, "end") + text(W / 2, y0 + 17, "0", 11.5, INK, "middle")
    if mark_words:
        out += text(1, 11, mark_words, 12, INK, "start", True)
    out += text(1, y0 + 35, f"One small dot is one {one}" if each == 1 and tall == high else f"One small dot is about {round(each * high / tall)} {more or one + 's'}", 11, SOFT)
    return svg(W, y0 + 40, out, label)


def tosses(made, yours, say, label):
    """200 traders who only toss a coin, and you among them"""
    lo, hi = min(made + [yours]), max(made + [yours])
    pad = (hi - lo) * 0.03 or 1
    lo, hi = lo - pad, hi + pad
    step = 8
    bins = int((W - 8) / step)
    piles = {}
    for v in made:
        b = int((v - lo) / (hi - lo) * (bins - 1))
        piles[b] = piles.get(b, 0) + 1
    tall = max(piles.values())
    y0 = 40 + tall * step
    at = 4 + (yours - lo) / (hi - lo) * (bins - 1) * step
    out = "".join(dot(4 + b * step, y0 - 5 - j * step, 3, "#b9b3a5") for b, k in piles.items() for j in range(k))
    zero = 4 + (0 - lo) / (hi - lo) * (bins - 1) * step
    out += f'<line x1="0" x2="{W}" y1="{y0 + 1}" y2="{y0 + 1}" stroke="#111214"/><line x1="{at:.1f}" x2="{at:.1f}" y1="20" y2="{y0}" stroke="{INK}" stroke-width="1.5"/>'
    out += dot(at, 22, 6, BLUE if yours > 0 else RED) + text(min(max(at, 50), W - 50), 10, f"You: {say(yours)}", 12, INK, "middle", True)
    if 24 < zero < W - 24:
        out += text(zero, y0 + 17, "0", 11.5, INK, "middle")
    out += text(1, y0 + 17, say(lo + pad), 11.5) + text(W - 1, y0 + 17, say(hi - pad), 11.5, INK, "end")
    out += text(1, y0 + 35, "One grey dot is one trader who tosses a coin", 11, SOFT)
    return svg(W, y0 + 40, out, label)


def line(points, before, say, when, label, wide=1000, high=300, band=None, words=("after fees", "before fees")):
    """the money after each day, dots connected. points, before: [(moment, sum so far, that day)]"""
    t0, t1 = points[0][0], points[-1][0]
    length = max((t1 - t0).total_seconds(), 1)
    vals = [v for _, v, _ in points] + [v for _, v, _ in before or []] + [0.0]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.08 or 1
    lo, hi = lo - pad, hi + pad
    right = 128 if wide > 500 else 6
    px = lambda t: 8 + (t - t0).total_seconds() / length * (wide - 16 - right)
    py = lambda v: 22 + (hi - v) / (hi - lo) * (high - 58)
    size = 14 if wide > 500 else 11.5
    out = ""
    if band:
        a, b = px(band[0]), px(band[1])
        out += f'<rect x="{a - 4:.1f}" y="18" width="{b - a + 8:.1f}" height="{high - 50}" rx="8" fill="#efe6d1"/>' + text(min(max((a + b) / 2, 80), wide - 80 - right), 12, band[2], size - 1, INK, "middle")
    out += f'<line x1="0" x2="{wide}" y1="{py(0):.1f}" y2="{py(0):.1f}" stroke="#cfc7b4" stroke-width="1"/>' + text(0, py(0) - 5, "0", size - 2, SOFT)
    if before:
        out += f'<path d="M{" L".join(f"{px(t):.1f} {py(v):.1f}" for t, v, _ in before)}" fill="none" stroke="#9a958a" stroke-width="1.5" stroke-dasharray="2 4" stroke-linecap="round"/>'
    out += f'<path d="M{" L".join(f"{px(t):.1f} {py(v):.1f}" for t, v, _ in points)}" fill="none" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>'
    most = max(abs(d) for _, _, d in points) or 1
    big = min(7 if wide > 500 else 4.5, max(1.2, 0.75 * (wide - 16 - right) / len(points)))
    out += "".join(dot(px(t), py(v), min(1.4, big) + big * math.sqrt(abs(d) / most), BLUE if d > 0 else RED, f"{when(t)}: {say(d, True)}, all together {say(v)}") for t, v, d in points if d)
    ends = [(py(points[-1][1]), say(points[-1][1]), words[0], True)] + ([(py(before[-1][1]), say(before[-1][1]), words[1], False)] if before else [])
    if wide > 500:
        ends.sort()
        if len(ends) == 2 and ends[1][0] - ends[0][0] < 40:
            mid = min(max((ends[0][0] + ends[1][0]) / 2, 44), high - 80)
            ends = [(mid - 20,) + ends[0][1:], (mid + 20,) + ends[1][1:]]
        for y, amount, w, bold in ends:
            out += text(wide - right + 10, y + 2, amount, 16, INK, "start", bold) + text(wide - right + 10, y + 17, w, 12, "#5b5e64")
    out += text(8, high - 10, when(t0), size - 1, "#5b5e64") + text(wide - right - 8 if wide > 500 else wide - 4, high - 10, when(t1), size - 1, "#5b5e64", "end")
    return svg(wide, high, out, label, "wide" if wide > 500 else "narrow")
