import json, math, os, sys


def med(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def tslope(pts):
    if len(pts) < 3:
        return None
    sl = []
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            sl.append((pts[b][1] - pts[a][1]) / (pts[b][0] - pts[a][0]))
    return med(sl)


def num(v, default=0.0):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return default
    return x if math.isfinite(x) else default


def project(g):
    d = [num(x) for x in (g.get("daily_visits") or [])]
    nz = [(i, x) for i, x in enumerate(d) if x > 0]
    vals = [x for _, x in nz]
    core = sorted(vals)[:-2] if len(vals) > 4 else vals
    cap = 3 * max(med(core), 1) if core else 1e18
    w = [(i, min(x, cap)) for i, x in nz]
    pts = [(i, math.log(x + 1)) for i, x in w]
    s_all = tslope(pts) or 0.0
    s_rec = tslope([p for p in pts if p[0] >= 6])
    slope = s_all if s_rec is None else 0.3 * s_rec + 0.7 * s_all
    level = med([x for _, x in w[-4:]]) if w else 0
    favr = num(g.get("favorites")) / max(num(g.get("visits")), 1)
    stay = max(0.35, min(1.25, 0.55 + 2.2 * favr + 0.02 * num(g.get("avg_session_min"))))
    ge = slope * stay
    if len(nz) <= 4:
        ge = min(ge, 0.05)
    ge = max(-0.06, min(0.22, ge))
    tot = sum(level * math.exp(ge * t * math.exp(-t / 60)) for t in range(1, 31))
    return num(g.get("visits")) + tot


def series(g):
    return [num(x) for x in (g.get("daily_visits") or [])]


def drift(games):
    est = [g for g in games if num(g.get("visits")) >= 25000]
    if not est:
        return 0.0, 0.0
    n = min(len(series(g)) for g in est)
    if n < 3:
        return 0.0, 0.0
    agg = [sum(series(g)[t] for g in est) for t in range(n)]
    a = tslope([(t, math.log(x + 1)) for t, x in enumerate(agg)]) or 0.0
    m = med([
        tslope([(t, math.log(x + 1)) for t, x in enumerate(series(g)) if x > 0]) or 0.0
        for g in est
    ])
    return a, m


def solve(snap):
    games = [g for g in (snap.get("games") or []) if g.get("id") is not None]
    scored = sorted(
        ((project(g), g["id"]) for g in games if num(g.get("visits")) < 25000),
        key=lambda x: (-x[0], x[1]),
    )
    picks = [gid for p, gid in scored if p >= 85000][:10]
    a, m = drift(games)
    if a < -0.007 and m < -0.017 and (not scored or scored[0][0] < 170000):
        picks = []
    return picks


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    for name in sorted(os.listdir(indir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(indir, name), encoding="utf-8") as f:
            snap = json.load(f)
        picks = solve(snap)
        out = os.path.join(outdir, name[:-3] + ".out")
        with open(out, "w", encoding="utf-8") as f:
            f.write(json.dumps({"ranked": picks}, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
