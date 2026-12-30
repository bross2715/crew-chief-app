#!/usr/bin/env python3 -I
"""Build sandiego/lap.json and sandiego/viewer.html from the handoff model.
No laps have been driven here: every line, speed and pedal is a computed ESTIMATE."""
import base64, json, pathlib, struct
import numpy as np
root = pathlib.Path(__file__).resolve().parent.parent
S = root / "sandiego"
g = json.load(open(S / "San_Diego_Replay_Geometry.json"))
asset = json.load(open(S / "track_asset.json"))
man = {"T%d" % i: None for i in range(1, 17)}
turn_at = g["turns"]

# road: resample every ~2 m
C = np.array(g["centers"], float); E = np.array(g["surfaceEdges"], float)
if np.allclose(C[0], C[-1]): C, E = C[:-1], E[:-1]
W = np.hypot(E[:, 0] - E[:, 3], E[:, 1] - E[:, 4])
d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[C[:, :2], C[:1, :2]], axis=0).T))]
L = d[-1]; n = int(round(L / 2)); s = np.arange(n) * L / n
per = lambda v: np.interp(s, d, np.r_[v, v[:1]])
x, y, z, w = per(C[:, 0]), per(C[:, 1]), per(C[:, 2]), per(W)
tx = np.roll(x, -1) - np.roll(x, 1); ty = np.roll(y, -1) - np.roll(y, 1); tl = np.hypot(tx, ty)
nx, ny = ty / tl, -tx / tl          # driver's right, same as the viewer

def line(margin, iters=12000):
    """Smoothest path inside the road: relax bending energy, clipped to the edges."""
    o = np.zeros(n); lim = np.maximum(w / 2 - margin, 0.2)
    for step, count in ((8, 2500), (4, 2500), (2, 3000), (1, 4000)):
        for _ in range(count):
            px, py = x + nx * o, y + ny * o
            bx = sum(c * np.roll(px, k * step) for k, c in zip((-2, -1, 0, 1, 2), (1, -4, 6, -4, 1)))
            by = sum(c * np.roll(py, k * step) for k, c in zip((-2, -1, 0, 1, 2), (1, -4, 6, -4, 1)))
            o = np.clip(o - (bx * nx + by * ny) / 16, -lim, lim)
    return o

def smooth(a, k):
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    return np.convolve(np.r_[a[-k:], a, a[:k]], ker, "valid")

def curvature(o):
    px, py = x + nx * o, y + ny * o; h = 3
    ax, ay = px - np.roll(px, h), py - np.roll(py, h); bx, by = np.roll(px, -h) - px, np.roll(py, -h) - py
    cr = ax * by - ay * bx
    k = 2 * cr / (np.hypot(ax, ay) * np.hypot(bx, by) * np.hypot(ax + bx, ay + by) + 1e-9)
    return smooth(k, 4), np.hypot(np.roll(px, -1) - px, np.roll(py, -1) - py)

def drive(o, grip):
    k, ds = curvature(o)
    lat, gas, brk, top = 11.0 * grip, 5.0 * grip, 10.0 * grip, 76.0
    v = np.minimum(np.sqrt(lat / (np.abs(k) + 1e-6)), top)
    for _ in range(3):
        for i in range(n):
            j = (i - 1) % n
            use = max(0.0, 1 - (v[j] ** 2 * abs(k[j]) / lat) ** 2) ** .5
            v[i] = min(v[i], (v[j] ** 2 + 2 * gas * (1 - (v[j] / 92) ** 2) * max(use, .25) * ds[j]) ** .5)
        for i in range(n - 1, -1, -1):
            j = (i + 1) % n
            use = max(0.0, 1 - (v[j] ** 2 * abs(k[j]) / lat) ** 2) ** .5
            v[i] = min(v[i], (v[j] ** 2 + 2 * brk * max(use, .35) * ds[i]) ** .5)
    dt = ds / ((v + np.roll(v, -1)) / 2)
    return v, np.r_[0, np.cumsum(dt)[:-1]], float(dt.sum())

def pedals(v):
    a = smooth((np.roll(v, -2) ** 2 - np.roll(v, 2) ** 2) / (8 * L / n), 3)
    return "".join("b" if q < -3 else "c" if q < -.6 else "f" if q > .7 or v[i] > 70 else "p" for i, q in enumerate(a))

# Pro estimate is scaled to the real 2026 Cup pole (2:14.788). Target and starter are easier steps.
margins = {"best": 1.3, "tg": 1.7, "avg": 2.3}
goal = {"best": 134.788, "tg": 138.0, "avg": 142.0}
lines = {}
for key in ("avg", "best", "tg"):
    o = line(margins[key]); lo, hi = .3, 2.5
    for _ in range(14):
        mid = (lo + hi) / 2
        if drive(o, mid)[2] > goal[key]: lo = mid
        else: hi = mid
    v, t, lap = drive(o, hi)
    lines[key] = {"o": np.round(o, 2).tolist(), "t": np.round(t, 3).tolist(), "mph": np.round(v * 2.23694, 1).tolist(), "lap": round(lap, 3)}
    if key != "avg": lines[key]["ped"] = pedals(v)

k_tg = curvature(np.array(lines["tg"]["o"]))[0]
rng = {}
man_path = S / "overlay_manifest.json"
man = json.load(open(man_path))["turns"]
turns = []
for name, info in man.items():
    if not name.startswith("T"): continue
    a, b = info["station_range"]; b = b or 1.0
    i0, i1 = int(a * n), max(int(a * n) + 2, int(b * n))
    ap = int(info["station"] * n)
    near = k_tg[max(0, ap - 20):ap + 20]
    left = near[np.argmax(np.abs(near))] > 0
    low = {key: int(round(min(lines[key]["mph"][i0:i1]))) for key in lines}
    ped = lines["best"]["ped"]; bk = [i for i in range(i0, min(i1, ap + 5)) if ped[i] == "b"]
    if bk:
        cue = "Estimate: brake about %d m before the apex, slow to about %d mph, then back to gas as the wheel opens." % (round((ap - bk[0]) * L / n / 10) * 10, low["best"])
    else:
        cue = "Estimate: little or no braking. Carry about %d mph and keep it smooth." % low["best"]
    turns.append({"t": name, "dir": "L" if left else "R", "a": a, "b": b, "apex": info["station"], **low, "cue": cue})

secs = []
for q in g["sectors"]:
    a, b = q["ranges"][0]; rec = {"id": q["id"], "name": q["name"], "a": a, "b": b}
    for key in lines:
        tt = np.r_[lines[key]["t"], lines[key]["lap"]]; ss = np.arange(n + 1) / n
        dur = float(np.interp(b, ss, tt) - np.interp(a, ss, tt))
        rec[key] = {"s": round(dur, 2), "mph": int(round((b - a) * L / dur * 2.23694))}
    secs.append(rec)

# scenery from the model
buf = (S / "San_Diego_Naval_Course.glb").read_bytes()
jl = struct.unpack("<I", buf[12:16])[0]; gl = json.loads(buf[20:20 + jl]); blob = buf[28 + jl:]
def acc(i):
    a = gl["accessors"][i]; bv = gl["bufferViews"][a["bufferView"]]
    dtype = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]; k = {"SCALAR": 1, "VEC3": 3}[a["type"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    assert bv.get("byteStride") in (None, k * np.dtype(dtype).itemsize)
    return np.frombuffer(blob, dtype, a["count"] * k, off).reshape(-1, k)
skip = ("Race lane", "Racing edge lines", "Street catch fence wires", "Display base", "Ellyson start finish stripe")
flat = ("Waterfront site", "San Diego Bay", "Airfield apron", "Runway backdrop", "Paddock apron", "Turn 9 hangar apron", "Pit access lane")
pos, col, pal, art = [], [], [], {}
for node in gl["nodes"]:
    name = node.get("name", "")
    if "mesh" not in node or name in skip: continue
    for p in gl["meshes"][node["mesh"]]["primitives"]:
        V = acc(p["attributes"]["POSITION"])[:, [0, 2, 1]] * np.array([1, -1, 1])
        idx = acc(p["indices"]).ravel() if "indices" in p else np.arange(len(V))
        rgb = gl["materials"][p["material"]]["pbrMetallicRoughness"].get("baseColorFactor", [1, 1, 1, 1])[:3]
        rgb = [round(float(c) ** (1 / 2.2), 3) for c in rgb]
        if rgb not in pal: pal.append(rgb)
        T = V[idx]; pos.append(T); col += [pal.index(rgb)] * (len(T) // 3)
        if name in flat or name.endswith("treads") or name.endswith(("roof", "flight deck", "hull")):
            hexc = "#%02x%02x%02x" % tuple(int(c * 255) for c in rgb)
            seg = "".join("M%.0f %.0fL%.0f %.0fL%.0f %.0fZ" % (a[0], -a[1], b[0], -b[1], c[0], -c[1]) for a, b, c in T.reshape(-1, 3, 3))
            art.setdefault(name, []).append('<path fill="%s" d="%s"/>' % (hexc, seg))
P = np.concatenate(pos); assert np.abs(P).max() < 3200
scene = {"p": base64.b64encode(np.round(P * 10).astype("<i2").tobytes()).decode(),
         "c": base64.b64encode(np.array(col, "u1").tobytes()).decode(), "pal": pal}
order = sorted(art, key=lambda k: (k not in flat, k != "San Diego Bay"))

data = {"L": round(float(L), 2), "n": n, "c": [np.round(x, 2).tolist(), np.round(y, 2).tolist()], "z": np.round(z, 2).tolist(),
        "w": np.round(w, 2).tolist(), "lines": lines, "turns": turns, "sectors": secs, "art": "".join("".join(art[k]) for k in order)}
json.dump(data, open(S / "lap.json", "w"), separators=(",", ":"))

v = (root / "cota" / "viewer.html").read_text()
def sub(a, b):
    global v
    assert v.count(a) == 1, a; v = v.replace(a, b)
i, j = v.index("var G=10,M=300"), v.index("strip(o,0,N,function(k){return -half(k)},half,0,")
load = """var bin=function(s){var a=atob(s),u=new Uint8Array(a.length);for(var i=0;i<a.length;i++)u[i]=a.charCodeAt(i);return u};
var P=new Int16Array(bin(SC.p).buffer),CI=bin(SC.c);for(var t=0;t<CI.length;t++){var q=[0,1,2].map(function(m){var b=t*9+m*3;return[P[b]/10,P[b+1]/10,P[b+2]/10]}),nn=nz(cr(sub(q[1],q[0]),sub(q[2],q[0]))),c=SC.pal[CI[t]];if(nn[2]<0)nn=[-nn[0],-nn[1],-nn[2]];q.forEach(function(p){o.push(p[0],p[1],p[2],nn[0],nn[1],nn[2],c[0],c[1],c[2])})}
"""
v = v[:i] + load + v[j:]
sub("gl.uniform1f(uT,1);draw(ground,ID,1);", "")
v = v.replace("var CAR=", "var SC=" + json.dumps(scene, separators=(",", ":")) + ";\nvar CAR=", 1)
(S / "viewer.html").write_text(v)
print("length m", round(float(L)), "width", w.min().round(1), w.max().round(1), {k: lines[k]["lap"] for k in lines})
print("top mph", {k: max(lines[k]["mph"]) for k in lines}, "min", {k: min(lines[k]["mph"]) for k in lines})
print([(t["t"], t["dir"], t["tg"]) for t in turns]); print(len(P) // 3, "tris", (S / "viewer.html").stat().st_size, (S / "lap.json").stat().st_size)
