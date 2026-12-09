#!/usr/bin/env python3
"""Blind-run and scoring harness for unslop evals. No model calls.

  score.py blind OUTDIR [--batches N] [--seed S]   write shuffled id+text batches (no spans, no labels)
  score.py score RESULTS_DIR [--mech]              score reviewer JSON against spans; --mech adds check_mechanical.py hits
Reviewer result files: RESULTS_DIR/batch-*.json = [{"id": "P01", "fires": [{"rule": 7, "quote": "..."}]}]
"""
import argparse, json, random, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEEDED = json.loads((HERE / "seeded.json").read_text())
CONTROL = json.loads((HERE / "control.json").read_text())


def norm(s):
    return re.sub(r"\s+", " ", s.lower()).strip(" .,;:!?\"'*")


def overlaps(quote, span):
    q, s = norm(quote), norm(span)
    if not q or not s:
        return False
    if q in s or s in q:
        return True
    qt, st = set(q.split()), set(s.split())
    return len(qt & st) / max(1, len(st)) >= 0.6


def items():
    return [dict(i, kind="seeded") for i in SEEDED] + [dict(i, kind="control") for i in CONTROL]


def blind(out, batches, seed):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pool = items()
    random.Random(seed).shuffle(pool)
    key = {}
    per = -(-len(pool) // batches)
    for b in range(batches):
        chunk = []
        for n, it in enumerate(pool[b * per:(b + 1) * per]):
            pid = f"P{b * per + n + 1:02d}"
            key[pid] = it["id"]
            chunk.append({"id": pid, "target": it["target"], "text": it["text"]})
        (out / f"batch-{b + 1}.in.json").write_text(json.dumps(chunk, indent=1, ensure_ascii=False))
    (out.parent / (out.name + "-key.json")).write_text(json.dumps(key, indent=1))
    print(f"{len(pool)} passages in {batches} batches; key at {out.name}-key.json (keep it away from reviewers)")


def mech_hits(item):
    p = HERE.parent / "scripts" / "check_mechanical.py"
    if not p.exists():
        return []
    r = subprocess.run([sys.executable, "-I", str(p), "--json", "--target", "plain" if item["target"].startswith("plain") else ("commit" if item["target"] == "commit message" else "markdown")],
                       input=item["text"], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return []


def score(res_dir, key_path, use_mech):
    res_dir = Path(res_dir)
    key = json.loads(Path(key_path).read_text())
    fires = {}
    for f in sorted(res_dir.glob("batch-*.json")):
        if f.name.endswith(".in.json"):
            continue
        for row in json.loads(f.read_text()):
            fires[key[row["id"]]] = row.get("fires", [])
    rep = {"seeded": [], "control": []}
    for it in items():
        model = fires.get(it["id"])
        if model is None:
            print("MISSING result for", it["id"], file=sys.stderr)
            model = []
        mech = mech_hits(it) if use_mech else []
        if it["kind"] == "seeded":
            hit_m = [f for f in model if overlaps(f.get("quote", ""), it["span"])]
            hit_s = [m for m in mech if overlaps(m.get("match", ""), it["span"])]
            rep["seeded"].append({"id": it["id"], "sign": it["sign"], "caught": bool(hit_m or hit_s),
                                  "by_rules": sorted({f["rule"] for f in hit_m}), "by_script": sorted({m["check"] for m in hit_s}),
                                  "other_fires": sorted({f["rule"] for f in model if f not in hit_m})})
        else:
            rep["control"].append({"id": it["id"], "group": it["group"], "date": it["date"],
                                   "flagged": bool(model or [m for m in mech if m["class"] == "ai-sign"]), "rules": sorted({f["rule"] for f in model}),
                                   "script": sorted({m["check"] for m in mech}), "quotes": [f.get("quote", "")[:80] for f in model]})
    s, c = rep["seeded"], rep["control"]
    rep["summary"] = {
        "seeded_total": len(s), "seeded_caught": sum(x["caught"] for x in s),
        "seeded_rate": round(100 * sum(x["caught"] for x in s) / max(1, len(s)), 1),
        "control_pre2023_flagged": sum(x["flagged"] for x in c if x["group"] == "pre2023"),
        "control_recent_flagged": sum(x["flagged"] for x in c if x["group"] == "recent"),
        "negatives_flagged": sum(x["flagged"] for x in c if x["group"] == "negative"),
        "negatives_total": sum(1 for x in c if x["group"] == "negative"),
        "missed": [f'{x["id"]} {x["sign"]}' for x in s if not x["caught"]],
    }
    return rep


def use_heldout(name="heldout"):
    """Swap in a frozen held-out set: positives act as seeded, negatives as controls."""
    global SEEDED, CONTROL
    h = json.loads((HERE / (name + ".json")).read_text())
    SEEDED, CONTROL = h["positives"], h["negatives"]


if __name__ == "__main__":
    if "--set" in sys.argv:
        i = sys.argv.index("--set")
        if sys.argv[i + 1] in ("heldout", "heldout2", "heldout3", "heldout4", "dev", "dev2"):
            use_heldout(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("blind"); b.add_argument("out"); b.add_argument("--batches", type=int, default=4); b.add_argument("--seed", type=int, default=20261209)
    sc = sub.add_parser("score"); sc.add_argument("results"); sc.add_argument("--key", required=True); sc.add_argument("--mech", action="store_true"); sc.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "blind":
        blind(a.out, a.batches, a.seed)
    else:
        r = score(a.results, a.key, a.mech)
        txt = json.dumps(r, indent=1, ensure_ascii=False)
        if a.out:
            Path(a.out).write_text(txt + "\n")
        print(json.dumps(r["summary"], indent=1, ensure_ascii=False))
