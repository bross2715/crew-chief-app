"""Coaching system Phase 1 backfill (idempotent). Adds schema, baselines, recommendations, retests to data.json.
Never edits laps, setups, tracks or coach rows. Computes only from stored laps. Unknown stays null."""
import json, statistics, sys, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data.json")
d = json.load(open(P))
d["schema"] = {
  "version": "coaching-p1/0.1.0",
  "evidence_labels": ["telemetry_imported","hud_timing","seen_replay","grok_read","heard_replay","driver_reported","game_tested","inference_or_unavailable"],
  "lap_optional_fields": ["session_id","cohort_id","clean","exclusion","precision_s","source"],
  "exclusions": ["warmup","traffic","caution","contact","damage","off_track","penalty","reset","interrupted","pit"],
  "note": "Existing lap rows are unchanged. status stays verified/reported/approx. Optional fields default to null.",
}
base = []
for t in d["tracks"]:
    L = [l for l in d["laps"] if l["track"] == t["track"] and l.get("series") == "main"]
    use = sorted(l["lap"] for l in L if l["status"] in ("verified", "reported"))
    n_approx = sum(1 for l in L if l["status"] == "approx")
    b = {"id": "BL-" + t["track"].upper().replace(" ", "")[:3], "track": t["track"], "origin": "backfill",
         "cohort": {"basis": "track only", "device": None, "setup_version": None, "layout_id": None, "traffic": None},
         "n_used": len(use), "n_excluded_approx": n_approx, "clean_known": 0,
         "best": use[0] if use else None,
         "median": round(statistics.median(use), 3) if use else None,
         "range": [use[0], use[-1]] if use else None,
         "status": "provisional" if len(use) >= 5 else ("low_confidence" if use else "none"),
         "caveat": "Built from logged laps only. Cleanliness, device and setup per lap are unknown, so this is a rough starting point, not a clean-lap baseline."}
    base.append(b)
d["baselines"] = base
smap = {"open": "active", "testing": "active", "improving": "improving"}
d["recommendations"] = [{"id": "REC-%03d" % (i + 1), "version": 1, "owner": "track_coach", "origin": "backfill from coach[]",
    "issue": c["issue"], "evidence": c["evidence"], "drill": c["drill"], "status": smap.get(c["status"], c["status"]),
    "tag": c.get("tag"), "retest_id": None} for i, c in enumerate(d["coach"])]
d.setdefault("retests", [])
json.dump(d, open(P, "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(base), "baselines", len(d["recommendations"]), "recs")
for b in base: print(b["track"], b["n_used"], b["best"], b["median"], b["status"])
