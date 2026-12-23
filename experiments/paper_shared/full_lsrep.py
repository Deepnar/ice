"""Papers 2 and 3: the numbers and tables of full LSREP (19 histories, every question at four points, dated baselines).

Sources, all tracked: experiments/final/results/UNION.json (union.py), EVIDENCE_FOUND.json (evidence_found.py),
SCA_UNION.json (sca_union.py); the dated/undated pairs and the official-judge vector runs come from ALL_RESULTS.json.
Called by generate_numbers.py; nothing here is typed by hand.

Keys: u-<suite>-<system> (ACC), -ci, -tok, -obs, -fam · ud-<suite>-<cut>-<baseline>-{diff,ci,p,n} (ICE minus it) ·
fp-<suite>-<system>-<point> · co-<suite>-<system>-<point> (the questions introduced by the 25% point, followed) ·
mv-<suite>-<system>-{lost,regained,rate} · ef-<suite>-<system>-{found,top10} · da-<suite>-<baseline>-{dated,undated,diff,ci}
"""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "experiments/final/results"
S = {"ICE": "ice", "vector": "vector", "long context": "long", "Mem0": "mem0", "A-Mem": "amem", "Graphiti": "graphiti",
     "ICE 2K": "ice2k", "vector 2K": "vector2k"}
NAME = {"ice": "ICE", "vector": "Plain vector", "long": "Long context", "mem0": "Mem0", "amem": "A-Mem", "graphiti": "Graphiti",
        "ice2k": "ICE, 2K", "vector2k": "Plain vector, 2K", "recent": "Recent only"}
SUITES = {"six": "six people", "priv": "private", "syn": "synthetic"}
POOLED = {"real": "real people (six + private)", "all": "all 19 histories"}
CUTS = {"all": "all", "in": "evidence inside 256K", "out": "evidence beyond 256K", "changed": "changed facts", "never": "never said",
        "strict": "all, strict (SCA)", "outstrict": "evidence beyond 256K, strict (SCA)"}
BINS = {"lt32": "<32K", "32to128": "32K-128K", "128to512": "128K-512K", "gt512": ">512K"}
T5 = 2.5706                      # Student's t, 97.5%, 5 degrees of freedom
POINTS = ("25", "50", "75", "100")
SYN, PRIV, SIX = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"), ("A", "SW", "LAP", "ICE2", "B"), ("STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")
SIX_WHAT = {"STORY": "a story universe and a strategy game", "NOVEL": "a science-fiction novel", "VIDEO": "a tool that turns stories into videos",
            "CIRCUIT": "circuit design by learning", "STUDENT": "a student: thesis, computer, videos", "DEMAND": "a company's demand forecasts"}
PRIV_WHAT = {"A": "creative writing", "SW": "a software project", "LAP": "a purchase decision",
             "ICE2": "technical planning, long pasted text", "B": "long-form world-building"}
# The names a reader sees. The saved files, the registration and the private repository keep the short codes; "ICE2" beside a system called ICE confused readers.
SHOWN = {"A": "FICTION", "SW": "SOFTWARE", "LAP": "PURCHASE", "ICE2": "PLANNING", "B": "WORLD"}
SYN_WHAT = {"S1": "decisions that change", "S2": "who said what", "S3": "long pasted material", "S4": "facts asked long after", "S5": "time and order",
            "S6": "standing preferences", "S7": "four projects interleaved", "S8": "S1 written formally", "S9": "facts each part of ICE needs"}
TYPES = ("fact_recall", "procedure_advice", "temporal", "multi_hop", "messy_variant", "cumulative", "aggregation", "preference", "update", "negative")


def load(name):
    return json.loads((RESULTS / name).read_text())


def numbers(n, j):
    u, ef = load("UNION.json"), load("EVIDENCE_FOUND.json")
    table = lambda k: u[SUITES[k]]["table"] if k in SUITES else u["cumulative"][POOLED[k]]["table"]
    cuts = lambda k: u[SUITES[k]]["cuts"] if k in SUITES else u["pooled"][POOLED[k]]
    second = load("LOCAL_SECOND.json")
    n.int("p20-prompts", second["prompts"], "LOCAL_SECOND")
    n.int("p20-complete", second["complete"], "LOCAL_SECOND")
    four = lambda k: u[SUITES[k]]["four_points"] if k in SUITES else u["cumulative"][POOLED[k]]["four_points"]
    for k in (*SUITES, *POOLED):
        src = f"UNION.{k}"
        for s, r in table(k).items():
            key = f"u-{k}-{S[s]}"
            n.pct(key, r["acc"], src)
            n.rate_interval(f"{key}-ci", r["acc_ci95"], src)
            n.int(f"{key}-tok", r["prompt_tokens"], src)
            n.int(f"{key}-obs", r["observations"], src)
            if "ice_minus" in r and S[s] in ("mem0", "amem", "graphiti"):
                n.diff(f"{key}-gap", r["ice_minus"]["diff"], src)
                n.interval(f"{key}-gapci", r["ice_minus"]["ci95"], src)
        for c, label in CUTS.items():
            r = cuts(k)[label]
            n.int(f"n-{k}-{c}", r["observations"], src)
            n.int(f"fam-{k}-{c}", r["families"], src)
            if c != "all":
                for s in ("ICE", "vector", "long context"):
                    n.pct(f"u-{k}-{c}-{S[s]}", r[s], src)
            for b, t in (("vector", r["vs_vector"]), ("long", r["vs_long"])):
                n.diff(f"ud-{k}-{c}-{b}-diff", t["diff"], src)
                n.interval(f"ud-{k}-{c}-{b}-ci", t["ci95"], src)
                n.put(f"ud-{k}-{c}-{b}-p", f"{t['p']:.4f}" if t["p"] < 0.001 else f"{t['p']:.3f}", src)
        for s, r in four(k).items():
            for p in POINTS:
                n.pct(f"fp-{k}-{S[s]}-{p}", r["acc"][p]["acc"], src + ".four_points")
                n.pct(f"co-{k}-{S[s]}-{p}", r["cohorts"]["25"].get(p), src + ".four_points")
                n.int(f"fptok-{k}-{S[s]}-{p}", r["prompt_tokens"][p], src + ".four_points")
                if S[s] == "ice":
                    n.int(f"fpn-{k}-{p}", r["acc"][p]["families"], src + ".four_points")
            lost, kept, again = (sum(m[x] for m in r["moves"].values()) for x in ("lost", "kept", "regained"))
            n.int(f"mv-{k}-{S[s]}-lost", lost, src + ".moves (the three steps together)")
            n.int(f"mv-{k}-{S[s]}-right", lost + kept, src + ".moves (the three steps together)")
            n.int(f"mv-{k}-{S[s]}-regained", again, src + ".moves (the three steps together)")
            n.pct(f"mv-{k}-{S[s]}-rate", lost / (lost + kept), src + ".moves (lost / right before)")
    for k in SUITES:
        asked = u[SUITES[k]]["asked"]
        n.int(f"asked-{k}", asked, "UNION.asked")
        for s in ("ICE", "vector", "long context"):
            n.int(f"ungraded-{k}-{S[s]}", asked - table(k)[s]["observations"], "UNION.asked - observations")
        for h, v in u[SUITES[k]]["beyond_window"].items():
            n.int(f"uh-{h.lower()}-out", v, "UNION.beyond_window")
    for s in ("ICE", "vector", "long context"):
        n.int(f"ungraded-all-{S[s]}", u["cumulative"][POOLED["all"]]["asked"] - table("all")[s]["observations"], "UNION.asked - observations")
    for k, name in (("real", POOLED["real"]), ("syn", "synthetic"), ("all", POOLED["all"])):
        for which, rows in u["cumulative"][name]["after_change"].items():
            for s, r in rows.items():
                key = f"ch-{k}-{S[s]}" + ("-shared" if which == "asked of every system" else "")
                for x in ("n", "current", "old", "neither"):
                    n.int(f"{key}-{x}", r[x], "UNION.after_change")
    for k in ("six", "priv"):
        for which, rows in u[SUITES[k]]["after_change"].items():
            for s, r in rows.items():
                for x in ("n", "current", "old", "neither"):
                    n.int(f"ch-{k}-{S[s]}" + ("-shared" if which == "asked of every system" else "") + f"-{x}", r[x], "UNION.after_change")
    for k, name in POOLED.items():
        once = u["cumulative"][name]["each_history_once"]
        n.put(f"once-{k}-n", str(once["histories"]), "UNION.each_history_once")
        for s in ("ICE", "vector", "long context"):
            n.pct(f"once-{k}-{S[s]}", once[s], "UNION.each_history_once")
        for b, v in once["ice_ahead_in"].items():
            n.put(f"ahead-{k}-{S[b]}", str(v), "UNION.each_history_once")
    for k, name in (("real", POOLED["real"]), ("syn", "synthetic")):
        for b, label in BINS.items():
            r = u["cumulative"][name]["by_distance"].get(label)
            if r:
                n.int(f"bin-{k}-{b}-n", r["observations"], "UNION.by_distance")
                for s in ("ICE", "vector", "long context"):
                    n.pct(f"bin-{k}-{b}-{S[s]}", r[s], "UNION.by_distance")
                n.diff(f"bin-{k}-{b}-gap", r["vs_vector"]["diff"], "UNION.by_distance")
                n.interval(f"bin-{k}-{b}-gapci", r["vs_vector"]["ci95"], "UNION.by_distance")
    manifest = json.loads((ROOT / "experiments/real_people/MANIFEST.json").read_text())["histories"]
    for h, m in manifest.items():
        n.int(f"ds-{h.lower()}-turns", m["pairs"], "real_people/MANIFEST.json")
        n.put(f"ds-{h.lower()}-tokens", f"{round(m['tokens'] / 1000)}K", "real_people/MANIFEST.json")
        n.int(f"ds-{h.lower()}-days", m["days"], "real_people/MANIFEST.json")
    n.int("ds-six-turns", sum(m["pairs"] for m in manifest.values()), "real_people/MANIFEST.json (sum)")
    n.put("ds-six-tokens", f"{round(sum(m['tokens'] for m in manifest.values()) / 1000):,}K", "real_people/MANIFEST.json (sum)")
    for k in SUITES:
        for s, r in u[SUITES[k]]["rates"].items():
            n.pct(f"old-{k}-{S[s]}", r["outdated_on_changed"], "UNION.rates")
            n.int(f"tpr-{k}-{S[s]}", r["tokens_per_right"], "UNION.rates")
        for h, r in u[SUITES[k]]["by_history"].items():
            n.int(f"uh-{h.lower()}-n", r["observations"], "UNION.by_history")
            n.int(f"uh-{h.lower()}-fam", r["families"], "UNION.by_history")
            for s in ("ICE", "vector", "long context"):
                n.pct(f"uh-{h.lower()}-{S[s]}", r[s], "UNION.by_history")
            n.diff(f"uh-{h.lower()}-gap", r["vs_vector"]["diff"], "UNION.by_history")
            n.interval(f"uh-{h.lower()}-gapci", r["vs_vector"]["ci95"], "UNION.by_history")
        for b, (low, high, bound) in u[SUITES[k]]["leave_one_out"].items():
            n.diff(f"loo-{k}-{S[b]}-min", low, "UNION.leave_one_out")
            n.diff(f"loo-{k}-{S[b]}-max", high, "UNION.leave_one_out")
            n.diff(f"loo-{k}-{S[b]}-bound", bound, "UNION.leave_one_out")
        for t, r in u[SUITES[k]]["by_type"].items():
            n.int(f"ut-{k}-{t}-n", r["observations"], "UNION.by_type")
            for s in ("ICE", "vector", "long context"):
                n.pct(f"ut-{k}-{t}-{S[s]}", r[s], "UNION.by_type")
    for b, col in (("vector", "vs_vector"), ("long", "vs_long")):           # the six as people: each one's gap counted once
        gaps = [u["six people"]["by_history"][h][col]["diff"] for h in SIX]
        mean, half = statistics.mean(gaps), T5 * statistics.stdev(gaps) / len(gaps) ** 0.5
        n.diff(f"people-{b}-diff", mean, "UNION.by_history (mean of the six people's gaps)")
        n.interval(f"people-{b}-ci", [mean - half, mean + half], "UNION.by_history (t interval, 5 degrees of freedom)")
    for k, name in (("syn", "synthetic"), ("priv", "private")):
        for c, r in u[name]["original_asks"].items():
            n.int(f"datok-{k}-{dict(bare_dated='vector', long_dated='long', bare_dated_b2000='vector2k')[c]}", r["prompt_tokens"], "UNION.original_asks")
    for k, name in {**SUITES, **POOLED, "realin": "real people, evidence inside 256K", "realout": "real people, evidence beyond 256K"}.items():
        t = ef["suites"][name]
        n.int(f"ef-{k}-n", t["questions"], "EVIDENCE_FOUND")
        for s, r in t["systems"].items():
            key = f"ef-{k}-{S[s]}"
            n.pct(key, r["found"], "EVIDENCE_FOUND")
            n.rate_interval(f"{key}-ci", r["found_ci95"], "EVIDENCE_FOUND")
            n.pct(f"{key}-top10", r["top10"], "EVIDENCE_FOUND")
            n.put(f"{key}-pieces", str(r["pieces"]), "EVIDENCE_FOUND")
            if "ice_minus" in r:
                n.diff(f"{key}-gap", r["ice_minus"]["found"]["diff"], "EVIDENCE_FOUND")
                n.interval(f"{key}-gapci", r["ice_minus"]["found"]["ci95"], "EVIDENCE_FOUND")
                n.diff(f"{key}-gap10", r["ice_minus"]["top10"]["diff"], "EVIDENCE_FOUND")
                n.interval(f"{key}-gap10ci", r["ice_minus"]["top10"]["ci95"], "EVIDENCE_FOUND")
    for name, by in ef["right_when_found"].items():
        k = next(a for a, b in SUITES.items() if b == name)
        for s, g in by.items():
            for x in (x for x in ("all", "part", "none") if x in g):
                n.pct(f"rf-{k}-{S[s]}-{x}", g[x][1], "EVIDENCE_FOUND.right_when_found")
                n.int(f"rf-{k}-{S[s]}-{x}-n", g[x][0], "EVIDENCE_FOUND.right_when_found")
    for k, name in (("syn", "synthetic (S1–S7, S9)"), ("priv", "private (A, SW, LAP, ICE2, B)")):
        for b, label, against in (("vector", "what dates add, vector", "ICE vs vector, dated"), ("long", "what dates add, long context", "ICE vs long context, dated"),
                                  ("vector2k", "what dates add, vector at 2K", "ICE vs vector at 2K, dated")):
            t, src = j["dated_baselines"][name]["all"][label], "ALL_RESULTS.dated_baselines"
            n.pct(f"da-{k}-{b}-dated", t["acc"][0], src)
            n.pct(f"da-{k}-{b}-undated", t["acc"][1], src)
            n.diff(f"da-{k}-{b}-diff", t["diff"], src)
            n.interval(f"da-{k}-{b}-ci", t["ci95"], src)
            t = j["dated_baselines"][name]["all"][against]
            n.pct(f"dg-{k}-{b}-ice", t["acc"][0], src)
            n.pct(f"dg-{k}-{b}-base", t["acc"][1], src)
            n.diff(f"dg-{k}-{b}-diff", t["diff"], src)
            n.interval(f"dg-{k}-{b}-ci", t["ci95"], src)
            n.int(f"dg-{k}-{b}-n", t["questions"], src)
    lm, src = load("LOCOMO_MEMORY.json"), "LOCOMO_MEMORY"                     # why LoCoMo hardly notices a small memory
    n.put("lm-words", f"{lm['answer_words']:.0f}", src)
    n.pct("lm-five", lm["answer_words_at_most_five"], src)
    n.int("lm-evidence", lm["evidence_tokens"]["median"], src)
    n.int("lm-evidence95", lm["evidence_tokens"]["p95"], src)
    for s, key in (("ICE", "ice"), ("ICE, 2K", "ice2k")):
        r = lm[s]
        for x in ("found", "all_found", "none_found"):
            n.pct(f"lm-{key}-{x.replace('_', '')}", r[x], src)
        for k in ("1", "5", "10"):
            n.pct(f"lm-{key}-top{k}", r["first_in_top"][k], src)
        for x in ("all", "part", "none"):
            n.pct(f"lm-{key}-j{x}", r[f"j_{x}"]["j"], src)
            n.int(f"lm-{key}-j{x}-n", r[f"j_{x}"]["n"], src)
    pay = load("PAYLOAD.json")                                               # what fills ICE's prompts
    for k, name in (("six", "six people"), ("priv", "private"), ("syn", "synthetic"), ("all", "all 19 histories"), ("real", "real people (six + private)"),
                    ("real2k", "real people, 2,000 tokens"), ("syn2k", "synthetic, 2,000 tokens"), ("loco", "LoCoMo"), ("lme", "LongMemEval-S")):
        r, src = pay[name], "PAYLOAD"
        n.int(f"py-{k}-tok", r["prompt_tokens"], src)
        for b, x in (("recent", "recent_turns"), ("memory", "evidence"), ("system", "system_prompt"), ("slots", "slots")):
            n.int(f"py-{k}-{b}", round(r["blocks"][x]["tokens"]), src)
            n.pct(f"py-{k}-{b}-share", r["blocks"][x]["share"], src)
        legs = (r.get("evidence") or {}).get("legs") or {}
        for leg, v in r["legs"].items():
            key = leg.replace("+", "")
            n.int(f"py-{k}-{key}-tok", round(v["tokens"]), src)
            n.pct(f"py-{k}-{key}-prompt", v["share_of_prompt"], src)
            n.pct(f"py-{k}-{key}-memory", v["share_of_memory"], src)
            if leg in legs:
                n.pct(f"py-{k}-{key}-reach", legs[leg]["reached"], src)
                n.pct(f"py-{k}-{key}-only", legs[leg]["only_this_leg"], src)
    kd = load("KEY_DATES.json")
    n.int("kd-asks", kd["every ask"]["affected"], "KEY_DATES")
    n.int("kd-registered", kd["the registered run"]["affected"], "KEY_DATES")
    n.int("kd-questions", len({k.rsplit("@", 1)[0] for k in kd["asks"]}), "KEY_DATES")
    for s in ("ICE", "vector", "long context"):
        n.pct(f"kd-{S[s]}", kd["every ask"][s]["without"], "KEY_DATES")
        n.pct(f"kd-changed-{S[s]}", kd["changed facts"][s]["without"], "KEY_DATES")
    for kind, r in u["newer_referent"].items():                              # revision 39
        n.int(f"rf39-{kind.split()[0]}-checked", r["checked"], "UNION.newer_referent")
        n.int(f"rf39-{kind.split()[0]}-newer", r["newer"], "UNION.newer_referent")
    pair = j["official_checks"].get("locomo_vector_paired")
    if pair:
        n.diff("lcp-diff", pair["diff"], "ALL_RESULTS.official_checks.locomo_vector_paired")
        n.interval("lcp-ci", pair["ci95"], "ALL_RESULTS.official_checks.locomo_vector_paired")
    lme, loc = j["official_checks"]["lme_vector"], j["official_checks"]["locomo_vector"]
    src = "ALL_RESULTS.official_checks"
    for key, x in (("dated", "bare_dated"), ("undated", "bare_vector"), ("dated2k", "bare_dated_b2000"), ("undated2k", "bare_b2000")):
        n.pct(f"lmev-{key}", lme[x]["accuracy"], src + ".lme_vector")
    n.diff("lmev-diff", lme["bare_dated"]["accuracy"] - lme["bare_vector"]["accuracy"], src + ".lme_vector")
    for key, x in (("dated", "bare_dated_b2000"), ("undated", "bare_b2000")):
        n.pct(f"lcv-{key}-j", loc[x]["all"]["j"], src + ".locomo_vector")
        n.pct(f"lcv-{key}-f1", loc[x]["f1"]["f1"], src + ".locomo_vector")
    for pair, v in j["official_checks"]["lme_vector_paired"].items():
        if pair == "full vs bare_dated":
            for x in ("only_ice", "only_vector"):
                n.int(f"lmep-{x.replace('_', '-')}", v[x], src + ".lme_vector_paired")
            n.put("lmep-p", f"{v['p']:.2f}", src + ".lme_vector_paired")
            n.diff("lmep-diff", v["diff"], src + ".lme_vector_paired")
            n.interval("lmep-ci", v["ci95"], src + ".lme_vector_paired")
    n.diff("lcv-diff", loc["bare_dated_b2000"]["all"]["j"] - loc["bare_b2000"]["all"]["j"], src + ".locomo_vector")
    if (RESULTS / "SCA_UNION.json").exists():
        sca = load("SCA_UNION.json")
        for k, name in {**SUITES, **POOLED}.items():
            for s, r in sca["suites"][name].items():
                for x in ("judged", "safe", "estimate", "core"):
                    n.pct(f"su-{k}-{S[s]}-{x}", r[x], "SCA_UNION")
                if "ice_minus" in r and S[s] in ("vector", "long", "mem0"):
                    for x in ("judged", "estimate"):
                        n.diff(f"su-{k}-{S[s]}-{x}-gap", r["ice_minus"][x]["diff"], "SCA_UNION")
                        n.interval(f"su-{k}-{S[s]}-{x}-gapci", r["ice_minus"][x]["ci95"], "SCA_UNION")


    if (RESULTS / "HUMAN_SIX.json").exists():                                # revision 36: two people on 60 of the six people's answers
        h, src = load("HUMAN_SIX.json"), "HUMAN_SIX"
        for g in ("1", "2"):
            r = h[f"grader_{g}"]
            n.int(f"h6-g{g}-n", r["graded"], src)
            n.int(f"h6-g{g}-same", round(r["vs_judge"]["agreement"] * r["graded"]), src)
            n.pct(f"h6-g{g}-agree", r["vs_judge"]["agreement"], src)
            n.put(f"h6-g{g}-kappa", f"{r['vs_judge']['kappa']:.2f}", src)
            b = r["judge_by_person"]
            n.int(f"h6-g{g}-up", b["partial"]["correct"] + b["incorrect"]["correct"], src)
            n.int(f"h6-g{g}-down", b["correct"]["partial"] + b["correct"]["incorrect"], src)
            n.int(f"h6-g{g}-never", h["never_said"][f"grader_{g}_with_judge"], src)
            c = r["claims_called_invented"]
            n.int(f"h6-g{g}-stated", c["stated"], src)
            n.int(f"h6-g{g}-decided", c["stated"] + c["not_stated"], src)
        n.int("h6-never-n", h["never_said"]["n"], src)
        n.int("h6-between-same", round(h["graders_agree"]["agreement"] * h["graders_agree"]["n"]), src)
        n.int("h6-between-n", h["graders_agree"]["n"], src)
        n.int("h6-flags", h["flags"]["n"], src)
        for c, name in (("full_default", "ice"), ("bare_dated", "vector"), ("long_dated", "long")):
            r = h["correct_by_system"][c]
            for k in ("n", "judge", "grader_1", "grader_2"):
                n.int(f"h6-{name}-{k.replace('grader_', 'g')}", r[k], src)
    bd, src = load("BREAKDOWNS.json"), "BREAKDOWNS"                              # the splits the cold review asked for
    groups = {"six": "six people", "priv": "private", "real": "real people", "syn": "synthetic", "all": "all 19 histories"}
    def row(key, r, where):
        n.int(f"{key}-n", r["observations"], where)
        for s in ("ICE", "vector", "long context"):
            n.pct(f"{key}-{S[s]}", r[s], where)
        for b, side in (("vs_vector", "vector"), ("vs_long", "long")):
            if r[b] and r[b]["ci95"]:
                n.diff(f"{key}-{side}-gap", r[b]["diff"], where)
                n.interval(f"{key}-{side}-gapci", r[b]["ci95"], where)
        for s in ("ICE", "vector"):
            if r.get(f"found {s}") is not None:
                n.pct(f"{key}-found-{S[s]}", r[f"found {s}"], where)
    for k, g in groups.items():
        for name, r in bd["so_far"][g].items():
            row(f"sf-{k}-{name.split()[0].lower() if name[0].isalpha() else 'from'}-{''.join(c for c in name.split()[-1 if name[0].isalpha() else 0] if c.isdigit())}", r, src + ".so_far")
        for name, r in bd["speaker"][g].items():
            row(f"sp-{k}-{name.split()[-1]}", r, src + ".speaker")
        for name, r in bd["old_value"][g].items():
            row(f"ov-{k}-{name.split()[0]}", r, src + ".old_value")
        t = bd["followed"][g]
        n.int(f"fo-{k}-n", t["followed"], src + ".followed")
        n.int(f"fo-{k}-first", t["first_point"], src + ".followed")
        for s in t:
            if s in S:
                for p in POINTS:
                    n.pct(f"fo-{k}-{S[s]}-{p}", t[s][p], src + ".followed")
        for s, m in bd["moves"][g].items():
            for x in ("lost", "right", "regained", "wrong"):
                n.int(f"mk-{k}-{S[s]}-{x}-same", m[f"{x}, same key"], src + ".moves")
                n.int(f"mk-{k}-{S[s]}-{x}-changed", m[f"{x}, key changed"], src + ".moves")
        if g in bd["quotes"]:
            for s in ("ICE", "vector"):
                n.pct(f"qt-{k}-{S[s]}", bd["quotes"][g][s], src + ".quotes")
        if g in bd["unit"]:
            n.diff(f"un-{k}-diff", bd["unit"][g]["diff"], src + ".unit")
            n.interval(f"un-{k}-ci", bd["unit"][g]["ci95"], src + ".unit")
    for s, r in bd["pieces"].items():
        n.int(f"pc-{S[s]}-mean", r["mean_tokens"], src + ".pieces")
        n.int(f"pc-{S[s]}-median", round(r["median_tokens"]), src + ".pieces")
    for k, v in bd["vector_pieces_from_the_user"].items():
        n.pct(f"pc-vector-user-{k[:4]}", v, src)
    for k, g in (("syn", "synthetic"), ("priv", "private")):
        for name, r in bd["estimators"][g].items():
            b, label = name.split(", ")
            for w, tag in (("per ask", "ask"), ("per question", "q")):
                key = f"es-{k}-{S[b]}-{'dated' if label == 'dates' else 'undated'}-{tag}"
                n.diff(key, r[w]["diff"], src + ".estimators")
                n.interval(key + "-ci", r[w]["ci95"], src + ".estimators")
    for h, r in bd["building"].items():
        for x, v in r.items():
            n.put(f"qb-{h.lower()}-{x.replace('_', '')}", "--" if v is None else f"{v:,}", src + ".building")
    for k, g in (("syn", "synthetic"), ("priv", "private")):
        n.int(f"bwreg-{k}", bd["registered_beyond_window"][g], src)
    shared = bd["speaker"]
    for k, g in (("real", "real people"), ("syn", "synthetic")):
        total = sum(r["observations"] for r in shared[g].values())
        for name, r in shared[g].items():
            n.pct(f"sp-{k}-{name.split()[-1]}-share", r["observations"] / total, src + ".speaker")
    if (RESULTS / "HUMAN_ALL.json").exists():                                # both rounds of the hand check together
        h = load("HUMAN_ALL.json")
        cells = {"all": h["all"], "syn": h["by_suite"]["synthetic"], "priv": h["by_suite"]["private"], "six": h["by_suite"]["six people"],
                 "ice": h["by_system"]["full_default"], "vector": h["by_system"]["vector"], "long": h["by_system"]["long"]}
        for k, r in cells.items():
            for x in ("answers", "verdicts", "agree", "judge_withheld", "judge_gave"):
                n.int(f"ha-{k}-{x.replace('judge_', '')}", r[x], "HUMAN_ALL")
            n.pct(f"ha-{k}-pct", r["agreement"], "HUMAN_ALL")
            n.rate_interval(f"ha-{k}-ci", r["agreement_ci95"], "HUMAN_ALL")
            n.put(f"ha-{k}-kappa", f"{r['kappa']:.2f}", "HUMAN_ALL")
        for who, r in h["private_by_person"].items():
            for x, v in r.items():
                n.int(f"ha-priv-{who}-{x.replace('judge_', '')}", v, "HUMAN_ALL.private_by_person")
        n.int("ha-between-n", h["between_people"]["n"], "HUMAN_ALL")
        n.int("ha-between-same", round(h["between_people"]["agreement"] * h["between_people"]["n"]), "HUMAN_ALL")
    if (RESULTS / "SCA_UNION.json").exists():
        for g, r in load("SCA_UNION.json").get("six_own_labels", {}).items():
            g = "g" + g[-1]
            for s in ("ICE", "vector", "long context"):
                t = r["systems"][s]
                n.pct(f"su6-{g}-{S[s]}", t["estimate"], "SCA_UNION.six_own_labels")
                if "ice_minus" in t:
                    n.diff(f"su6-{g}-{S[s]}-gap", t["ice_minus"]["estimate"]["diff"], "SCA_UNION.six_own_labels")
                    n.interval(f"su6-{g}-{S[s]}-gapci", t["ice_minus"]["estimate"]["ci95"], "SCA_UNION.six_own_labels")
    for h in SIX:                                                            # evidence found, person by person
        t = ef["histories"][h]
        n.int(f"efh-{h.lower()}-n", t["questions"], "EVIDENCE_FOUND.histories")
        for s, r in t["systems"].items():
            n.pct(f"efh-{h.lower()}-{S[s]}", r["found"], "EVIDENCE_FOUND.histories")
    for k, g in {"six": "six people", "priv": "private", "real": "real people (six + private)", "syn": "synthetic", "all": "all 19 histories"}.items():
        t = ef["four_points"][g]                                             # evidence found at the four points, every system
        n.int(f"ep-{k}-followed", t["followed"], "EVIDENCE_FOUND.four_points")
        for p in POINTS:
            n.int(f"ep-{k}-n-{p}", t["questions"][p], "EVIDENCE_FOUND.four_points")
            for s in t["every"]:
                n.pct(f"ep-{k}-{S[s]}-{p}", t["every"][s][p], "EVIDENCE_FOUND.four_points")
                n.pct(f"eq-{k}-{S[s]}-{p}", t["same"][s][p], "EVIDENCE_FOUND.four_points")
    for s, r in ef["suites"][SUITES["six"]]["systems"].items():
        n.pct(f"ef-six-{S[s]}-whole", r["complete"], "EVIDENCE_FOUND")
    evaluation_numbers(n, j)


MOVED = {"prompt": "prompt: LoCoMo F1, Mem0's plain-retrieval prompt to its memory-system prompt", "readerf1": "answering model: LoCoMo F1, GPT-4o-mini to Muse Spark 1.2",
         "readerj": "answering model: LoCoMo J, GPT-4o-mini to Muse Spark 1.2", "judge": "judge: LongMemEval, Muse Spark 1.3 to the official GPT-4o, the same answers",
         "datelme": "dates: LongMemEval, vector search", "dateloco": "dates: LoCoMo J, vector search at 2,000 tokens"}
TOKENS = {"mem0": "1{,}764", "mem0g": "3{,}616", "zep": "3{,}911", "amemre": "2{,}520", "langmem": "127", "openai": "4{,}437", "full": "26{,}031",       # Mem0's Table 2
          "amem": "2{,}520", "amemfull": "16{,}910"}                                                                                                # A-Mem's Table 1
PRINTED = {"mem0": "Mem0", "mem0g": "Mem0, graph", "zep": "Zep", "langmem": "LangMem", "openai": "OpenAI", "amemre": "A-Mem, re-run by Mem0's authors", "amem": "A-Mem",
           "amemfull": "Whole conversation"}


def evaluation_numbers(n, j):
    """Paper 3's own question, what a score measures: SCORE_MOVES (score_moves.py), WHY_WRONG (why_wrong.py), WHO_IS_ASKED (who_is_asked.py)."""
    mv, why, who = load("SCORE_MOVES.json"), load("WHY_WRONG.json"), load("WHO_IS_ASKED.json")
    for key, name in MOVED.items():
        t = mv["changes"][name]
        n.pct(f"sm-{key}-before", t["before"], "SCORE_MOVES")
        n.pct(f"sm-{key}-after", t["after"], "SCORE_MOVES")
        n.diff(f"sm-{key}-diff", t["diff"], "SCORE_MOVES")
        n.interval(f"sm-{key}-ci", t["ci95"], "SCORE_MOVES")
    for name, t in mv["orders"].items():
        test, pair = name.split(", ")
        key = f"so-{dict(zip(('LoCoMo J', 'LSREP synthetic', 'LSREP private'), ('loco', 'syn', 'priv')))[test]}-{pair.replace(' minus ', '-')}"
        n.diff(f"{key}-diff", t["diff"], "SCORE_MOVES.orders")
        n.interval(f"{key}-ci", t["ci95"], "SCORE_MOVES.orders")
    for key, name in PRINTED.items():
        t = mv["printed"][name]
        n.put(f"pr-{key}-f1", f"{t['f1']:.1f}", "SCORE_MOVES.printed (question-weighted from the printed categories)")
        if "j_printed" in t:
            n.put(f"pr-{key}-j", f"{t['j_printed']:.1f}", "SCORE_MOVES.printed (Mem0's Table 2)")
            n.put(f"pr-{key}-jhead", f"{t['j_as_headed']:.2f}", "SCORE_MOVES.printed")
            n.put(f"pr-{key}-jdata", f"{t['j_as_meant']:.2f}", "SCORE_MOVES.printed")
        n.put(f"pr-{key}-tok", TOKENS[key], "typed from the paper's own table")
    n.put("pr-full-j", "72.9", "Mem0's Table 2, full context")
    n.put("pr-full-tok", TOKENS["full"], "Mem0's Table 2, full context")
    n.pct("who-lme-assistant", who["longmemeval"]["assistant_only"], "WHO_IS_ASKED")
    n.int("who-lme-marked", who["longmemeval"]["marked"], "WHO_IS_ASKED")
    for k, g in (("real", "real"), ("syn", "synthetic"), ("lme", "LongMemEval, the sessions that hold the answers")):
        for r in ("user", "assistant"):
            n.int(f"wl-{k}-{r}", round(who["words"][g][r]["median_words"]), "WHO_IS_ASKED.words")
    n.int("wl-loco", round(who["words"]["LoCoMo, either speaker"]["median_words"]), "WHO_IS_ASKED.words")
    for k, g in (("real", "real"), ("six", "six people"), ("syn", "synthetic")):
        for name, r in who["by_reply_length"][g].items():
            key = f"rl-{k}-{name.split('-')[0].rstrip('+')}"
            n.int(f"{key}-n", r["questions"], "WHO_IS_ASKED.by_reply_length")
            n.diff(f"{key}-gap", r["diff"], "WHO_IS_ASKED.by_reply_length")
            n.interval(f"{key}-gapci", r["ci95"], "WHO_IS_ASKED.by_reply_length")
            for s in ("ICE", "vector"):
                n.pct(f"{key}-found-{S[s]}", r[s]["found"], "WHO_IS_ASKED.by_reply_length")
                n.pct(f"{key}-{S[s]}", r[s]["acc"], "WHO_IS_ASKED.by_reply_length")
    v, src = j["official_checks"]["locomo_vector"], "ALL_RESULTS.official_checks.locomo_vector"
    for label, cond in (("undated", "bare_b2000"), ("dated", "bare_dated_b2000")):
        n.pct(f"lcv-time-{label}", v[cond]["2"]["j"], src)
        n.pct(f"lcv-rest-{label}", sum(v[cond][c]["j"] * v[cond][c]["n"] for c in "134") / sum(v[cond][c]["n"] for c in "134"), src)
    v = j["official_checks"]["lme_vector"]
    for label, cond in (("undated", "bare_vector"), ("dated", "bare_dated")):
        t = v[cond]["by_type"]["temporal-reasoning"]
        n.pct(f"lmev-time-{label}", t["accuracy"], "ALL_RESULTS.official_checks.lme_vector")
        n.int("lmev-time-n", t["n"], "ALL_RESULTS.official_checks.lme_vector") if label == "dated" else None
        rest = [x for k, x in v[cond]["by_type"].items() if k != "temporal-reasoning"]
        n.pct(f"lmev-rest-{label}", sum(x["accuracy"] * x["n"] for x in rest) / sum(x["n"] for x in rest), "ALL_RESULTS.official_checks.lme_vector")
    for k, g in (("real", "real people"), ("six", "six people"), ("priv", "private"), ("syn", "synthetic")):
        for s, r in why[g].items():
            if s == "layers":
                continue
            w, o, x = r["wrong"], r["old"], r["lost"]
            key = f"ww-{k}-{S[s]}"
            n.int(f"{key}-n", w["n"], "WHY_WRONG")
            for b in ("all", "part", "none"):
                n.pct(f"{key}-{b}", w.get(b, 0) / w["n"], "WHY_WRONG", 0)
            n.int(f"{key}-old", o["n"], "WHY_WRONG")
            n.int(f"{key}-oldasks", o["asks"], "WHY_WRONG")
            n.int(f"{key}-oldthere", o["all"], "WHY_WRONG")
            if x["n"]:
                n.int(f"{key}-lost", x["n"], "WHY_WRONG")
                n.int(f"{key}-lostthere", x["text_there"], "WHY_WRONG")
                n.int(f"{key}-lostfell", x["text_fell"], "WHY_WRONG")
        for s, cells in why[g]["layers"].items():
            n.int(f"ly-{k}-{S[s]}-asks", sum(v["asks"] for c, v in cells.items() if c != "given"), "WHY_WRONG.layers")
            for c in ("both", "new only", "old only", "neither"):
                r = cells.get(c, dict(asks=0, old_given=0))
                n.int(f"ly-{k}-{S[s]}-{c.split()[0]}", r["asks"], "WHY_WRONG.layers")
                n.int(f"ly-{k}-{S[s]}-{c.split()[0]}-old", r["old_given"], "WHY_WRONG.layers")
    for k, g in (("real", "real people"), ("six", "six people"), ("syn", "synthetic")):              # both layers in the prompt, the three together
        lay = [why[g]["layers"][s] for s in ("ICE", "vector", "long context")]
        n.int(f"ly-{k}-three-old", sum(v["old_given"] for c in lay for x, v in c.items() if x != "given"), "WHY_WRONG.layers")
        n.int(f"ly-{k}-three-both-old", sum(c["both"]["old_given"] for c in lay), "WHY_WRONG.layers")
        for s in ("ICE", "vector", "long context"):
            for x in ("questions", "histories", "questions_both"):
                n.int(f"ly-{k}-{S[s]}-given-{x.replace('_', '')}", why[g]["layers"][s]["given"][x], "WHY_WRONG.layers")
    fk = load("FOUND_KEPT_READ.json")                                         # found, kept, read: the same questions for all six
    for k, g in (("real", "real"), ("six", "six people"), ("syn", "synthetic")):                        # old values with both layers shown, and without
        for s in ("ICE", "vector", "long context", "three"):
            q, key = fk["old_rate"][g][s], f"or-{k}-{S.get(s, s)}"
            n.int(f"{key}-bothn", q["both"][1], "FOUND_KEPT_READ.old_rate")
            n.int(f"{key}-n", q["both"][1] + q["otherwise"][1], "FOUND_KEPT_READ.old_rate")
            n.pct(f"{key}-both", q["both_share"], "FOUND_KEPT_READ.old_rate")
            n.pct(f"{key}-rest", q["otherwise_share"], "FOUND_KEPT_READ.old_rate")
            n.diff(f"{key}-diff", q["diff"], "FOUND_KEPT_READ.old_rate")
            n.interval(f"{key}-ci", q["ci95"], "FOUND_KEPT_READ.old_rate")
    for k, g in (("priv", "private"), ("syn", "synthetic")):
        n.int(f"fk-{k}-n", fk[g]["with_evidence"], "FOUND_KEPT_READ")
        n.int(f"fk-{k}-changed", fk[g]["ICE"]["changed"], "FOUND_KEPT_READ")
        for pair, q in fk[g]["pairs"].items():                                # both found everything: the same questions for the two
            x, y = (S[s] for s in pair.split(" vs "))
            key = f"fp-{k}-{x}-{y}"
            n.int(f"{key}-n", q["n"], "FOUND_KEPT_READ.pairs")
            n.pct(f"{key}-first", q["first"], "FOUND_KEPT_READ.pairs")
            n.pct(f"{key}-second", q["second"], "FOUND_KEPT_READ.pairs")
            n.diff(f"{key}-diff", q["diff"], "FOUND_KEPT_READ.pairs")
            n.interval(f"{key}-ci", q["ci95"], "FOUND_KEPT_READ.pairs")
        for s in ("ICE", "vector", "long context", "Mem0", "A-Mem", "Graphiti"):
            q, key = fk[g][s], f"fk-{k}-{S[s]}"
            n.pct(f"{key}-found", q["found"], "FOUND_KEPT_READ")
            for x in ("right", "right_all_found", "right_none_found"):
                tag = x.replace("_found", "").replace("_", "")
                n.int(f"{key}-{tag}-n", q[x]["n"], "FOUND_KEPT_READ")
                n.pct(f"{key}-{tag}", q[x]["share"], "FOUND_KEPT_READ")
                n.rate_interval(f"{key}-{tag}-ci", q[x]["ci95"], "FOUND_KEPT_READ")
            n.int(f"{key}-wrong", q["wrong"], "FOUND_KEPT_READ")
            n.int(f"{key}-wrongthere", q["wrong_all_found"], "FOUND_KEPT_READ")
            n.int(f"{key}-old", q["old_given"], "FOUND_KEPT_READ")
            n.int(f"{key}-oldthere", q["old_given_both"] + q["old_given_new_only"], "FOUND_KEPT_READ")
        for tag, group in (("raw", ("ICE", "vector", "long context")), ("kept", ("Mem0", "A-Mem", "Graphiti"))):
            n.int(f"fk-{k}-{tag}-old", sum(fk[g][s]["old_given"] for s in group), "FOUND_KEPT_READ")
            n.int(f"fk-{k}-{tag}-oldthere", sum(fk[g][s]["old_given_both"] + fk[g][s]["old_given_new_only"] for s in group), "FOUND_KEPT_READ")
    qm, src = load("QUESTION_MIX.json"), "QUESTION_MIX"                       # what the review of 2026-12-16 asked for
    for x in ("as_asked", "synthetic_mix", "between"):
        n.diff(f"mix-{x.replace('_', '')}", qm[x]["diff"], src)
        n.interval(f"mix-{x.replace('_', '')}-ci", qm[x]["ci95"], src)
    n.pct("mix-syn-assistant", qm["synthetic_share_assistant"], src)
    for k in ("real", "synthetic"):
        n.int(f"cl-words-{k[:4].rstrip('t')}", qm["cited_reply_words"][k], src + ".cited_reply_words")
        for side, v in qm["vector_found"][k].items():
            n.pct(f"vm-{k[:4].rstrip('t')}-{side}-turn", v["turn"], src + ".vector_found")
            n.pct(f"vm-{k[:4].rstrip('t')}-{side}-message", v["message"], src + ".vector_found")
    for k in ("real", "synthetic"):
        for a, v in qm["vector_found_by_length"][k].items():
            n.pct(f"vm-{'syn' if k != 'real' else k}-{a}-message", v["message"], src + ".vector_found_by_length")
    for side, v in qm["words_found"]["real"].items():
        for s in ("ICE", "vector"):
            n.pct(f"wf-real-{side}-{S[s]}", v[s]["share"], src + ".words_found")
    for k, v in qm["longmemeval_dated"].items():
        n.diff(f"lmeb-{k}-diff", v["diff"], src + ".longmemeval_dated")
        n.interval(f"lmeb-{k}-ci", v["ci95"], src + ".longmemeval_dated")
    tc = qm["threads_and_counting"]
    n.int("tc-n", tc["n"], src + ".threads_and_counting")
    for s in ("ICE", "vector", "long context"):
        n.pct(f"tc-{S[s]}", tc[s]["share"], src + ".threads_and_counting")
    ag = qm["agreement"]
    n.pct("ag-weighted", ag["weighted"], src + ".agreement")
    n.int("ag-author", ag["verdicts_by_the_author"], src + ".agreement")
    n.int("ag-verdicts", ag["verdicts"], src + ".agreement")
    n.int("ag-six-same", ag["six_people_graders_agree"][0], src + ".agreement")
    n.int("ag-six-n", ag["six_people_graders_agree"][1], src + ".agreement")
    for k, g in (("real", "real people"), ("syn", "synthetic")):              # the three systems that read raw text, together
        three = [why[g][s]["old"] for s in ("ICE", "vector", "long context")]
        n.int(f"ww-{k}-three-old", sum(x["n"] for x in three), "WHY_WRONG")
        n.int(f"ww-{k}-three-oldthere", sum(x["all"] for x in three), "WHY_WRONG")
    n.int("pr-cat-single", 841, "LoCoMo's data file, category 4: questions")
    n.int("pr-cat-multi", 282, "LoCoMo's data file, category 1: questions")
    n.put("pr-cat-single-turns", "1.1", "LoCoMo's data file, category 4: evidence turns a question")
    n.put("pr-cat-multi-turns", "3.1", "LoCoMo's data file, category 1: evidence turns a question")
    for key, name in (("25", "at 25%"), ("100", "at 100%"), ("in", "evidence inside 256K"), ("out", "evidence beyond 256K")):     # plain vector minus long context
        n.diff(f"vl-real-{key}", mv["vector_long"][name]["diff"], "SCORE_MOVES.vector_long")
        n.interval(f"vl-real-{key}-ci", mv["vector_long"][name]["ci95"], "SCORE_MOVES.vector_long")
        n.pct(f"vl-real-{key}-long", mv["vector_long"][name]["before"], "SCORE_MOVES.vector_long")
        n.pct(f"vl-real-{key}-vector", mv["vector_long"][name]["after"], "SCORE_MOVES.vector_long")
    asked, payload = load("WHAT_IS_ASKED.json"), load("PAYLOAD.json")
    for k, g in (("six", "six people"), ("priv", "private"), ("syn", "synthetic"), ("all", "all")):
        r = asked[g]
        n.int(f"qm-{k}-words", round(r["words"]), "WHAT_IS_ASKED")
        n.int(f"qm-{k}-most", r["times_most"], "WHAT_IS_ASKED")
        for x in ("items", "turns", "times"):
            n.put(f"qm-{k}-{x}", f"{r[f'{x}_mean']:.1f}", "WHAT_IS_ASKED")
        for x in ("several_turns", "replaced"):
            n.pct(f"qm-{k}-{x.split('_')[0]}", r[x], "WHAT_IS_ASKED")
        b = payload[{"all": "all 19 histories"}.get(k, g)]["blocks"]
        n.int(f"pb-{k}-fixed", round(b["system_prompt"]["tokens"] + b["user_message"]["tokens"]), "PAYLOAD.blocks")
        n.int(f"pb-{k}-recent", round(b["recent_turns"]["tokens"]), "PAYLOAD.blocks")
        n.int(f"pb-{k}-memory", round(b["evidence"]["tokens"] + b["slots"]["tokens"]), "PAYLOAD.blocks")


def evaluation_tables(R, line):
    sm = lambda k: (R(f"sm-{k}-before"), R(f"sm-{k}-after"), f"{R(f'sm-{k}-diff')} {R(f'sm-{k}-ci')}")
    out = {}
    against = lambda a, b, k: f"{R(k + '-diff')} {R(k + '-ci')}"
    rows = [line("LongMemEval, 2K", [R("lmev-undated2k"), R("lmev-dated2k"), R("lmeoff-ice2k-decided"), against(0, 0, "lmeb-2k")]),
            line("LongMemEval, ICE's budget", [R("lmev-undated"), R("lmev-dated"), R("lmeoff-ice-decided"), against(0, 0, "lmeb-own")]),
            line("LoCoMo, J, 2K", [R("lcv-undated-j"), R("lcv-dated-j"), R("lj-4omini-ice2k"), against(0, 0, "lcp")]),
            line("LSREP, synthetic", [R("da-syn-vector-undated"), R("da-syn-vector-dated"), R("acc-syn-ice"), f"{R('es-syn-vector-dated-ask')} {R('es-syn-vector-dated-ask-ci')}"]),
            line("LSREP, the author's", [R("da-priv-vector-undated"), R("da-priv-vector-dated"), R("acc-priv-ice"), f"{R('es-priv-vector-dated-ask')} {R('es-priv-vector-dated-ask-ci')}"])]
    out["dates_decide"] = grid("@{}lrrrl@{}", r"Test & No dates & With dates & ICE & ICE minus vector with dates (points)", rows,
                               [r" & \multicolumn{2}{c}{Plain vector search (\%)} & & \\", r"\cmidrule(lr){2-3}"])
    rows = []
    for k, title in (("priv", "The author's histories"), ("syn", "Synthetic")):
        rows.append(rf"\multicolumn{{6}}{{@{{}}l}}{{\emph{{{title}, {R(f'fk-{k}-n')} questions}}}} \\")
        rows += [line(r"\quad " + NAME[s], [R(f"fk-{k}-{s}-found"), f"{R(f'fk-{k}-{s}-rightall')} {R(f'fk-{k}-{s}-rightall-ci')}", R(f"fk-{k}-{s}-rightall-n"), R(f"fk-{k}-{s}-right"),
                                             f"{R(f'fk-{k}-{s}-oldthere')} of {R(f'fk-{k}-{s}-old')}"], s == "ice") for s in ("ice", "vector", "long", "amem", "mem0", "graphiti")]
    out["found_kept"] = grid("@{}lrlrrr@{}", r"System & Found (\%) & Right once all found (\%) & Questions & Right overall (\%) & Update there when old value given", rows)
    rows = []
    for k, title in (("six", "Six people"), ("priv", "The author's"), ("syn", "Synthetic")):
        rows.append(rf"\multicolumn{{7}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        rows += [line(r"\quad " + NAME[s], [R(f"ly-{k}-{s}-asks"), R(f"ww-{k}-{s}-old"), *[R(f"ly-{k}-{s}-{c}-old") for c in ("both", "new", "old", "neither")]], s == "ice")
                 for s in ("ice", "vector", "long", "amem", "mem0", "graphiti") if R(f"ly-{k}-{s}-asks") != "--"]
    out["layers"] = grid("@{}lrrrrrr@{}", r"System & after a change & value given & both & new only & old only & neither", rows,
                         [r" & Questions & Old & \multicolumn{4}{c}{\ldots{} and in the prompt then (count)} \\", r"\cmidrule(l){4-7}"])
    rows = [line(("The author's" if k == "priv" else "Synthetic") + ", " + NAME[s], [R(f"ctrl-{k}-n"), R(f"ctrl-{k}-{s}-fetched"), R(f"ctrl-{k}-{s}-worse"), R(f"ctrl-{k}-{s}-better")], s == "ice")
            for k in ("syn", "priv") for s in ("ice", "vector", "long")]
    out["no_memory"] = grid("@{}lrrrr@{}", r"Histories, system & Prompts & Given memory (\%) & Worse for it (\%) & Better for it (\%)", rows)
    moved = lambda what, a, where, d: line(what, [a, where, *d])
    rows = [moved("Dates in the memory", "not shown, then shown", "vector, LongMemEval", sm("datelme")),
            moved("", "the same", "vector, LoCoMo J", sm("dateloco")),
            moved("Answer prompt", "for search, then for memory", "ICE, LoCoMo F1", sm("prompt")),
            moved("Answering model", "GPT-4o-mini, then Muse Spark 1.2", "ICE, LoCoMo J", sm("readerj")),
            moved("", "hosted, then small and local", "ICE, LSREP, author's", (R("localans-priv-cloud"), R("localans-priv-local"), f"{R('localans-priv-diff')} {R('localans-priv-ci')}")),
            moved("Judge", "Muse Spark 1.3, then GPT-4o", "ICE, LongMemEval", sm("judge")),
            moved("Nothing", "the same run twice", "three systems, S1", ("", "", rf"at most \RA{{runtorun-vector-acc}}"))]
    out["one_change"] = grid("@{}lllrrl@{}", r"What changes & From, to & Measured on & Before (\%) & After (\%) & Change (points)", rows)
    out["one_change_single"] = grid("@{}lllrrl@{}", r"What changes & From, to & Measured on & Before (\%) & After (\%) & Change (points)",
                                    [r for r in rows if "localans" not in r])   # the single paper drops the local-model row (2026-12-21)
    six = (("ice", "ICE"), ("vector", "Plain vector, no dates"), ("long", "Long context, no dates"), ("mem0", "Mem0"), ("amem", "A-Mem"), ("graphiti", "Graphiti"))
    rows = [line(t, [R(f"locomo-j-{k}"), R(f"locomo-f1-{k}"), R(f"acc-syn-{k}"), R(f"acc-priv-{k}"), f"{R(f'lost-syn-{k}')} {R(f'lost-ci-syn-{k}')}", f"{R(f'lost-priv-{k}')} {R(f'lost-ci-priv-{k}')}"], k == "ice") for k, t in six]
    out["two_benchmarks"] = grid("lrrrrll", r"System & J & F1 & Synthetic & The author's & Synthetic & The author's", rows,
                                 [r" & \multicolumn{2}{c}{LoCoMo (\%)} & \multicolumn{2}{c}{LSREP, ACC (\%)} & \multicolumn{2}{c}{LSREP: right, then wrong when asked again (\%)} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(l){6-7}"])
    rows = []
    for k, title in (("real", "Real conversations (11)"), ("syn", "Synthetic (8)")):
        rows.append(rf"\multicolumn{{8}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        for b, t in (("0", "under 150 words"), ("150", "150 to 400"), ("400", "400 to 800"), ("800", "over 800")):
            q = f"rl-{k}-{b}"
            if R(f"{q}-n") != "--":
                rows.append(line(r"\quad " + t, [R(f"{q}-n"), r"\OursCell " + R(f"{q}-found-ice"), R(f"{q}-found-vector"), R(f"vm-{k}-{b}-message"), r"\OursCell " + R(f"{q}-ice"), R(f"{q}-vector"), f"{R(q + '-gap')} {R(q + '-gapci')}"]))
    out["reply_length"] = grid("@{}lrrrrrrl@{}", r"Length of the reply asked about & Questions & ICE & Vector & Vector, the reply itself & ICE & Vector & ICE minus vector (points)", rows,
                               [r" & & \multicolumn{3}{c}{Evidence found (\%)} & \multicolumn{3}{c}{ACC (\%)} \\", r"\cmidrule(lr){3-5}\cmidrule(l){6-8}"])
    mem0, amem, zep = r"Mem0's paper~\citep{chhikara2025mem0}", r"A-Mem's paper~\citep{xu2025amem}", r"Zep's paper~\citep{rasmussen2025zep}"
    here = "this study"
    pr = lambda name, by, k: line(name, [by, "", R(f"pr-{k}-f1"), R(f"pr-{k}-j"), R(f"pr-{k}-tok"), "--", "--"])
    rows = [pr("A-Mem", amem, "amem"), pr("A-Mem", mem0, "amemre"), pr("Mem0", mem0, "mem0"), pr("Mem0, with graph", mem0, "mem0g"), pr("Zep (Graphiti's service)", mem0, "zep"),
            line("Zep (Graphiti's service)", [zep, "", "--", "--", "--", "63.8", "1.6K"]), r"\midrule",
            line("Whole conversation", [amem, "", R("pr-amemfull-f1"), "--", R("pr-amemfull-tok"), "--", "--"]), line("Whole conversation", [mem0, "", "--", R("pr-full-j"), R("pr-full-tok"), "--", "--"]),
            line("Whole conversation", [zep, "", "--", "--", "--", "55.4", "115K"]), r"\midrule",
            line("Plain vector, no dates", [here, "2K", R("lcv-undated-f1"), R("lcv-undated-j"), "2K", R("lmev-undated2k"), "2K"]),
            line("Plain vector, with dates", [here, "2K", R("lcv-dated-f1"), R("lcv-dated-j"), "2K", R("lmev-dated2k"), "2K"]),
            line("ICE", [here, "2K", R("lsf1-zep4omini-ice2k"), R("lj-4omini-ice2k"), R("lj-4omini-ice2k-tok"), R("lmeoff-ice2k-decided"), R("lmeoff-ice2k-tok")], True), r"\addlinespace",
            line("Plain vector, no dates", [here, "ICE's", "--", "--", "--", R("lmev-undated"), R("lmetok-vector")]),
            line("Plain vector, with dates", [here, "ICE's", "--", "--", "--", R("lmev-dated"), R("lmetok-vector")]),
            line("ICE", [here, "ICE's", R("lsf1-zep4omini-ice"), R("lj-4omini-ice"), R("lj-4omini-ice-tok"), R("lmeoff-ice-decided"), R("lmeoff-ice-tok")], True)]
    out["published"] = grid("@{}lllrrrrr@{}", r"System & Reported by & Memory & F1 (\%) & J (\%) & Tokens & Score (\%) & Tokens", rows,
                            [r" & & & \multicolumn{3}{c}{LoCoMo (1{,}540 questions)} & \multicolumn{2}{c}{LongMemEval-S} \\", r"\cmidrule(lr){4-6}\cmidrule(l){7-8}"])
    own, plainp, mem = "this study's", "Mem0's, for plain search", "Mem0's, for memory"
    mini, spark, muse = "GPT-4o-mini", "Muse Spark 1.2", "Muse Spark 1.3"
    run = lambda what, prompt, model, judge, tok, f1, j, ours=False: line(what, [prompt, model, judge, tok, f1, j], ours)
    rows = [r"\multicolumn{7}{@{}l}{\emph{LoCoMo, 1{,}540 questions}} \\"]
    rows += [run(t, own, spark, muse, R(f"locomo-tok-{k}"), R(f"locomo-f1-{k}"), R(f"locomo-j-{k}"), k.startswith("ice")) for k, t in (("ice", "ICE"), ("ice2k", "ICE, 2K"), *six[1:])]
    rows += [r"\addlinespace"] + [run(t, plainp, spark, "--", R(f"lj-4omini-{k}-tok"), R(f"lsf1-rag-{k}"), "--", True) for k, t in (("ice", "ICE"), ("ice2k", "ICE, 2K"))]
    rows += [r"\addlinespace"] + [run(t, mem, spark, mini, R(f"lj-4omini-{k}-tok"), R(f"lsf1-zep-{k}"), R(f"lj-muse-{k}"), True) for k, t in (("ice", "ICE"), ("ice2k", "ICE, 2K"))]
    rows += [run("ICE, 2K", mem, "GPT-4.1-mini", "GPT-4.1-mini", R("lj-41mini-ice2k-tok"), R("lsf1-zep41mini-ice2k"), R("lj-41mini-ice2k"), True)]
    rows += [run(t, mem, mini, mini, R(f"lj-4omini-{k}-tok"), R(f"lsf1-zep4omini-{k}"), R(f"lj-4omini-{k}"), True) for k, t in (("ice", "ICE"), ("ice2k", "ICE, 2K"))]
    rows += [run(f"Plain vector, 2K, {t} dates", mem, mini, mini, "2K", R(f"lcv-{k}-f1"), R(f"lcv-{k}-j")) for k, t in (("undated", "no"), ("dated", "with"))]
    rows += [r"\addlinespace", r"\multicolumn{7}{@{}l}{\emph{LongMemEval-S, 100 questions; the judge's score stands under J}} \\"]
    rows += [run(t, own, spark, muse, R(f"lmetok-{k}"), "", R(f"lme-{k}"), k == "ice") for k, t in (("ice", "ICE"), ("vector", "Plain vector, no dates"), ("fullctx", "Whole history"), ("oracle", "Only the evidence"))]
    rows += [run("ICE", own, spark, "GPT-4o (official)", R("lmetok-ice"), "", R("lmemuse-decided"), True)]
    theirs = "LongMemEval's"
    rows += [run(t, theirs, mini, "GPT-4o (official)", R(f"lmeoff-{k}-tok"), "", R(f"lmeoff-{k}-decided"), True) for k, t in (("ice", "ICE"), ("ice2k", "ICE, 2K"))]
    rows += [run(t, theirs, mini, "GPT-4o (official)", tok, "", R(f"lmev-{k}")) for k, t, tok in (("undated", "Plain vector, no dates", R("lmetok-vector")), ("undated2k", "Plain vector, 2K, no dates", "2K"),
                                                                                ("dated", "Plain vector, with dates", R("lmetok-vector")), ("dated2k", "Plain vector, 2K, with dates", "2K"))]
    out["public_runs"] = grid("@{}llllrrr@{}", r"System & Answer prompt & Answering model & Judge & Tokens & F1 (\%) & J (\%)", rows)
    cols = ("six", "priv", "syn", "all")
    per = lambda t, f: line(t, [f(k) for k in cols])
    share = lambda k, w: R(f"sp-{k}-{w}-n") if R(f"sp-{k}-{w}-n") != "--" else "0"
    part = lambda t: rf"\multicolumn{{5}}{{@{{}}l}}{{\emph{{{t}}}}} \\"
    rows = [part("How many (counts)"), per(r"\quad Questions asked", lambda k: R(f"n-{k}-all")), per(r"\quad Different questions", lambda k: R(f"fam-{k}-all")),
            per(r"\quad Times one question is asked, mean", lambda k: R(f"qm-{k}-times")), per(r"\quad Times one question is asked, most", lambda k: R(f"qm-{k}-most")),
            part("What one question holds"), per(r"\quad Words in the question, median", lambda k: R(f"qm-{k}-words")), per(r"\quad Items its key requires, mean", lambda k: R(f"qm-{k}-items")),
            per(r"\quad Turns its key cites, mean", lambda k: R(f"qm-{k}-turns")), per(r"\quad Share citing more than one turn (\%)", lambda k: R(f"qm-{k}-several")),
            part("What it asks for (counts)"), per(r"\quad A fact that had replaced an older one", lambda k: R(f"n-{k}-changed")), per(r"\quad Something never said", lambda k: R(f"n-{k}-never")),
            per(r"\quad Evidence in the user's words only", lambda k: share(k, "user")), per(r"\quad Evidence in the assistant's words only", lambda k: share(k, "assistant")), per(r"\quad Evidence in both", lambda k: share(k, "both")),
            per(r"\quad Evidence inside the last 256K tokens", lambda k: R(f"n-{k}-in")), per(r"\quad Evidence farther back", lambda k: R(f"n-{k}-out")),
            part("What fills ICE's prompt (mean tokens)"), per(r"\quad Instructions and the question", lambda k: R(f"pb-{k}-fixed")), per(r"\quad Recent turns, the same for every system that retrieves", lambda k: R(f"pb-{k}-recent")),
            per(r"\quad Memory", lambda k: R(f"pb-{k}-memory"))]
    out["what_is_asked"] = grid("@{}lrrrr@{}", r" & Six people & The author's & Synthetic & All 19", rows)
    rows = []
    for k, title in (("real", "Real conversations (11)"), ("syn", "Synthetic (8)")):
        rows.append(rf"\multicolumn{{8}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        for s in ("ice", "vector", "long"):
            q = f"ww-{k}-{s}"
            rows.append(line(r"\quad " + NAME[s], [R(f"{q}-n"), *[R(f"{q}-{b}") for b in ("all", "part", "none")], R(f"{q}-lost"), R(f"{q}-lostthere"), R(f"{q}-lostfell")], s == "ice"))
    out["why_wrong"] = grid("@{}lrrrrrrr@{}", r"System & (count) & All & Part & None & Count & Text all there & Less of it there", rows,
                            [r" & Wrong & \multicolumn{3}{c}{Needed text in prompt (\%)} & \multicolumn{3}{c}{Right, then wrong (count)} \\", r"\cmidrule(lr){3-5}\cmidrule(l){6-8}"])
    return out


def grid(columns, header, rows, above=()):
    return "\n".join([rf"\begin{{tabular}}{{{columns}}}", r"\toprule", *above, header + r" \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"])


def tables(n):
    plain = {k: p for k, _, p, _ in n.rows}
    R = lambda k: rf"\R{{{k}}}" if k in plain else "--"
    val = lambda k: float(plain[k].replace(",", "")) if k in plain and plain[k] not in ("--",) else None

    def best(keys):
        have = [val(k) for k in keys if val(k) is not None]
        return [rf"\Best{{{R(k)}}}" if len(have) > 1 and val(k) == max(have) else R(k) for k in keys]

    def line(label, keys, ours=False):
        return (r"\OursRow " if ours else "") + " & ".join([label, *keys]) + r" \\"

    def ice_first(cells):                                     # the systems are the columns, ICE the first of them
        return [r"\OursCell " + cells[0], *cells[1:]]

    out = {}
    cols = ("all", "six", "priv", "syn")
    by_col = {k: dict(zip(("ice", "vector", "long"), best([f"u-{k}-{s}" for s in ("ice", "vector", "long")]))) for k in cols}
    rows = [line(NAME[s], [*[by_col[k][s] for k in cols], R(f"u-all-{s}-tok")], s == "ice") for s in ("ice", "vector", "long")]
    rows += [r"\midrule", line("Questions asked (count)", [*[R(f"n-{k}-all") for k in cols], ""]), line("Different questions (count)", [*[R(f"fam-{k}-all") for k in cols], ""])]
    out["full_main"] = grid("lrrrrr", r"System & All 19 & Six people & The author's & Synthetic & Tokens a prompt", rows,
                            [r" & \multicolumn{4}{c}{ACC (\%)} & \\", r"\cmidrule(lr){2-5}", r" & & \multicolumn{2}{c}{Real conversations} & & \\", r"\cmidrule(lr){3-4}"])
    rows = []
    for c, title in (("all", "Every question"), ("in", "Evidence inside the window"), ("out", "Evidence beyond the window")):
        rows.append(rf"\multicolumn{{7}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        for k, name in (("six", "Six people"), ("priv", "The author's"), ("syn", "Synthetic"), ("all", "All 19 histories")):
            keys = [f"u-{k}-{s}" if c == "all" else f"u-{k}-{c}-{s}" for s in ("ice", "vector", "long")]
            gap = lambda b: f"{R(f'ud-{k}-{c}-{b}-diff')} {R(f'ud-{k}-{c}-{b}-ci')}"
            rows.append(line(r"\quad " + name, [R(f"n-{k}-{c}"), *ice_first(best(keys)), gap("vector"), gap("long")]))
        rows.append(r"\addlinespace")
    out["full_gaps"] = grid("@{}lrrrrll@{}", r"Histories & Questions & \OursCell ICE & Vector & Long & Vector & Long context", rows[:-1],
                            [r" & & \multicolumn{3}{c}{ACC (\%)} & \multicolumn{2}{c}{ICE minus (points, 95\%)} \\", r"\cmidrule(lr){3-5}\cmidrule(l){6-7}"])
    rows = []
    for k, name in (("all", "All 19 histories"), ("six", "Six people"), ("priv", "The author's"), ("syn", "Synthetic")):
        rows.append(rf"\multicolumn{{9}}{{@{{}}l}}{{\emph{{{name}}}}} \\")
        systems = [s for s in ("ice", "vector", "long", "mem0") if f"fp-{k}-{s}-25" in plain]
        point = {p: dict(zip(systems, best([f"fp-{k}-{s}-{p}" for s in systems]))) for p in POINTS}
        follow = {p: dict(zip(systems, best([f"fo-{k}-{s}-{p}" for s in systems if f"fo-{k}-{s}-{p}" in plain]))) for p in POINTS}
        rows += [line(r"\quad " + NAME[s], [*[point[p][s] for p in POINTS], *[follow[p][s] for p in POINTS]], s == "ice") for s in systems]
        rows += [line(r"\quad Different questions", [*[R(f"fpn-{k}-{p}") for p in POINTS], rf"\multicolumn{{4}}{{c}}{{the same {R(f'fo-{k}-n')}}}"]), r"\addlinespace"]
    head = " & ".join(rf"{p}\%" for p in POINTS)
    out["four_points"] = grid("@{}lrrrrrrrr@{}", f" & {head} & {head}", rows[:-1],
                              [r" & \multicolumn{4}{c}{Every question by then (\%)} & \multicolumn{4}{c}{Same questions, followed (\%)} \\",
                               r"\cmidrule(lr){2-5}\cmidrule(l){6-9}"])
    syn = {"ice": "acc-syn-ice", "vector": "acc-syn-vector", "vectord": "da-syn-vector-dated", "long": "acc-syn-long", "longd": "da-syn-long-dated",
           "amem": "acc-syn-amem", "mem0": "acc-syn-mem0", "graphiti": "acc-syn-graphiti", "recent": "acc-syn-recent"}
    names = {"ice": "ICE", "vector": "Plain vector, no dates (registered)", "vectord": "Plain vector, with dates", "long": "Long context, no dates (registered)",
             "longd": "Long context, with dates", "amem": "A-Mem", "mem0": "Mem0", "graphiti": "Graphiti", "recent": "Recent only"}
    marks = [dict(zip(syn, best([v.replace("syn", k) for v in syn.values()]))) for k in ("syn", "priv")]
    tok = lambda k, s: R(f"datok-{k}-{s[:-1]}" if s.endswith("d") else f"tok-{k}-{s}")
    rows = [line(names[s], [marks[0][s], tok("syn", s), marks[1][s], tok("priv", s)], s == "ice") for s in syn]
    out["first_stage"] = grid("lrrrr", r"System & ACC (\%) & Prompt tokens & ACC (\%) & Prompt tokens", rows,
                              [r" & \multicolumn{2}{c}{Synthetic} & \multicolumn{2}{c}{The author's} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}"])
    order = ("ice", "vector", "ice2k", "vector2k", "amem", "mem0", "graphiti")
    marks = {k: dict(zip(order, best([f"ef-{k}-{s}" for s in order]))) for k in cols}
    rows = [line(NAME[s], [*[marks[k][s] for k in cols], R(f"ef-real-{s}-top10"), R(f"ef-syn-{s}-top10"), R(f"ef-all-{s}-pieces")], s.startswith("ice")) for s in order]
    out["evidence_found"] = grid("lrrrrrrr", r"System & All 19 & Six people & The author's & Synthetic & Real & Synthetic & Pieces (count)", rows,
                                 [r" & \multicolumn{4}{c}{Evidence found (\%)} & \multicolumn{2}{c}{in the top ten pieces (\%)} & \\", r"\cmidrule(lr){2-5}\cmidrule(lr){6-7}"])
    short = [s for s in order if not s.endswith("2k")]                      # the main text's version: every history, then the same real questions at four points
    marks = {k: dict(zip(short, best([f"ef-{k}-{s}" for s in short]))) for k in cols} | {p: dict(zip(short, best([f"eq-real-{s}-{p}" for s in short]))) for p in POINTS}
    rows = [line(NAME[s], [marks[k][s] for k in (*cols, *POINTS)], s == "ice") for s in short]
    rows += [r"\midrule", line("Questions (count)", [*[R(f"ef-{k}-n") for k in cols], rf"\multicolumn{{4}}{{c}}{{the same {R('ep-real-followed')}}}"])]
    out["evidence_main"] = grid("@{}lrrrrrrrr@{}", r"System & All 19 & Six people & The author's & Synthetic & " + " & ".join(rf"{p}\%" for p in POINTS), rows,
                                [r" & \multicolumn{4}{c}{Every question (\% found)} & \multicolumn{4}{c}{Real people, followed (\% found)} \\", r"\cmidrule(lr){2-5}\cmidrule(l){6-9}"])
    per = {h: dict(zip(order, best([f"efh-{h.lower()}-{s}" for s in order]))) for h in SIX}
    tail = {x: dict(zip(order, best([f"ef-six-{s}{x}" for s in order]))) for x in ("", "-whole", "-top10")}
    rows = [line(NAME[s], [*[per[h][s] for h in SIX], *[tail[x][s] for x in tail]], s.startswith("ice")) for s in order]
    rows += [r"\midrule", line("Questions", [*[R(f"efh-{h.lower()}-n") for h in SIX], R("ef-six-n"), "", ""])]
    by_person = rows
    rows = []
    for k, title in (("six", "Six people"), ("priv", "The author's"), ("syn", "Synthetic")):
        rows.append(rf"\multicolumn{{9}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        mark = {(w, p): dict(zip(order, best([f"{w}-{k}-{s}-{p}" for s in order]))) for w in ("ep", "eq") for p in POINTS}
        rows += [line(r"\quad " + NAME[s], [mark[w, p][s] for w in ("ep", "eq") for p in POINTS], s.startswith("ice")) for s in order]
        rows += [line(r"\quad Questions", [*[R(f"ep-{k}-n-{p}") for p in POINTS], rf"\multicolumn{{4}}{{c}}{{the same {R(f'ep-{k}-followed')}}}"]), r"\addlinespace"]
    head4 = " & ".join(rf"{p}\%" for p in POINTS)
    out["evidence_points"] = grid("@{}lrrrrrrrr@{}", f" & {head4} & {head4}", rows[:-1],
                                  [r" & \multicolumn{4}{c}{Every question by then (\%)} & \multicolumn{4}{c}{Same questions, followed (\%)} \\", r"\cmidrule(lr){2-5}\cmidrule(l){6-9}"])
    rows = by_person
    out["evidence_by_person"] = grid("lrrrrrrrrr", "System & " + " & ".join(SIX) + r" & All six & Whole & Top ten", rows,
                                     [r" & \multicolumn{9}{c}{\%} \\", r"\cmidrule(l){2-10}"])
    cell = lambda k, name, ours=False: line(r"\quad " + name, [R(f"ha-{k}-{x}") for x in ("answers", "verdicts", "pct", "ci", "kappa", "withheld", "gave")], ours)
    out["human_all"] = grid("lrrrlrrr", r"Answers & Answers & Verdicts & Agree (\%) & 95\% & $\kappa$ & Judge stricter & Judge looser".replace("Answers & Answers", " & Answers", 1), [
        line("All", [R(f"ha-all-{x}") for x in ("answers", "verdicts", "pct", "ci", "kappa", "withheld", "gave")]),
        r"\multicolumn{8}{l}{\emph{By suite}} \\", cell("syn", "Synthetic"), cell("six", "Six people"), cell("priv", "The author's (graded by the author only)"),
        r"\multicolumn{8}{l}{\emph{By system}} \\", cell("ice", "ICE", True), cell("vector", "Plain vector"), cell("long", "Long context")])
    rows = []
    for title, hs, what in (("Six people (public)", SIX, SIX_WHAT), ("The author's", PRIV, PRIV_WHAT), ("Synthetic (released)", SYN + ("S8",), SYN_WHAT)):
        rows.append(rf"\multicolumn{{8}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        rows += [line(r"\quad " + (f"{SHOWN[h]} ({h})" if h in SHOWN else h), [what[h], *[R(f"ds-{h.lower()}-{x}") for x in ("turns", "tokens", "days")], R(f"uh-{h.lower()}-fam"), R(f"uh-{h.lower()}-n"), R(f"uh-{h.lower()}-out")]) for h in hs]
    out["histories_full"] = grid("@{}llrrrrrr@{}", r"History & What it is & Turns & Tokens & Days & Different & Asked & Beyond window", rows)
    def gap(k):
        return f"{R(f'ud-{k}-all-vector-diff')} {R(f'ud-{k}-all-vector-ci')}"

    tests = [("LongMemEval-S$^{b}$", "100", "lmeoff-ice-decided", "lmev-dated", "--", rf"$p$ {R('lmep-p')}"),
             ("LoCoMo (J), 2K memory$^{b}$", "1{,}540", "lj-4omini-ice2k", "lcv-dated-j", "--", f"{R('lcp-diff')} {R('lcp-ci')}"),
             ("BEAM, 100K tokens$^{c}$", "400", "beam100k-ice", "beam100k-vector", "beam100k-long", f"{R('iv-beam100k-vector-diff')} {R('iv-beam100k-vector-ci')}"),
             ("BEAM, 500K tokens$^{c}$", "100", "beam500k-ice", "beam500k-vector", "beam500k-long", f"{R('iv-beam500k-vector-diff')} {R('iv-beam500k-vector-ci')}"),
             ("LSREP, synthetic", R("n-syn-all"), "u-syn-ice", "u-syn-vector", "u-syn-long", gap("syn")), None,
             ("LSREP, author's", R("n-priv-all"), "u-priv-ice", "u-priv-vector", "u-priv-long", gap("priv")),
             ("LSREP, six people", R("n-six-all"), "u-six-ice", "u-six-vector", "u-six-long", gap("six"))]
    rows = [r"\midrule" if t is None else line(t[0], [t[1], *ice_first(best(list(t[2:5]))), t[5]]) for t in tests]
    out["who_wins"] = grid("@{}lrrrrl@{}", r"Test & Questions & \OursCell ICE & Vector & Long context & ICE minus vector", rows)
    # the single paper's copy prints LongMemEval's paired difference and interval where paper 3's (frozen) prints McNemar's p
    tests[0] = tests[0][:5] + (f"{R('lmep-diff')} {R('lmep-ci')}",)
    flip = {0: "plm", 1: "plc-tenconversations", 7: "prs-sixpeople"}     # no answering model, no judge: evidence found at 2K
    flipcell = lambda i: f"{R(flip[i] + '-real2kplainminuswhole-neg')} {R(flip[i] + '-real2kplainminuswhole-negci')}" if i in flip else "--"
    rows = [r"\midrule" if t is None else line(t[0], [t[1], *ice_first(best(list(t[2:5]))), t[5], flipcell(i)]) for i, t in enumerate(tests)]
    out["who_wins_single"] = grid("@{}lrrrrll@{}", r"Test & Questions & \OursCell ICE & Vector & Long context & ICE minus vector & No model: found at 2K", rows)
    cells = lambda k, sys, tag="": [R(f"ch-{k}-{sys}{tag}-{x}") for x in ("current", "old", "neither")]
    rows = [line(NAME[x], [*cells("six", x), *cells("priv", x), *cells("syn", x)], x == "ice") for x in ("ice", "vector", "long")]
    heads = " & ".join(rf"\multicolumn{{3}}{{c}}{{{t} ({R(f'ch-{k}-ice-n')})}}" for k, t in (("six", "Six people"), ("priv", "The author's"), ("syn", "Synthetic")))
    out["after_change"] = grid("lrrrrrrrrr", "System" + " & Current & Old & Neither" * 3, rows, [f" & {heads} \\\\", r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(lr){8-10}"])
    rows = [line(NAME[x], [*cells("priv", x, "-shared"), *cells("syn", x, "-shared")], x == "ice") for x in ("ice", "vector", "long", "amem", "mem0", "graphiti")]
    heads = " & ".join(rf"\multicolumn{{3}}{{c}}{{{t} ({R(f'ch-{k}-ice-shared-n')})}}" for k, t in (("priv", "The author's"), ("syn", "Synthetic")))
    out["after_change_shared"] = grid("lrrrrrr", "System" + " & Current & Old & Neither" * 2, rows, [f" & {heads} \\\\", r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}"])
    both = lambda key: [R(f"{key}-n"), *ice_first([R(f"{key}-{x}") for x in ("ice", "vector", "long")]), f"{R(key + '-vector-gap')} {R(key + '-vector-gapci')}", R(f"{key}-found-ice"), R(f"{key}-found-vector")]
    above = [r" & & \multicolumn{3}{c}{ACC (\%)} & & \multicolumn{2}{c}{Evidence found (\%)} \\", r"\cmidrule(lr){3-5}\cmidrule(l){7-8}"]
    rows = []
    for k, title in (("real", "Real conversations (11)"), ("syn", "Synthetic (8)")):
        rows.append(rf"\multicolumn{{8}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        rows += [line(r"\quad " + t, both(f"sp-{k}-{w}")) for w, t in (("user", "the user's own message"), ("assistant", "the assistant's reply"), ("both", "both")) if f"sp-{k}-{w}-n" in plain]
        if k == "real":
            rows.append(r"\multicolumn{8}{@{}l}{\emph{Of these, the six people}} \\")
            rows += [line(r"\quad " + t, both(f"sp-six-{w}")) for w, t in (("user", "the user's own message"), ("assistant", "the assistant's reply"), ("both", "both"))]
    out["speaker"] = grid("@{}lrrrrlrr@{}", r"The evidence is in & Questions & ICE & Vector & Long & ICE minus vector (points) & ICE & Vector", rows, above)
    rows = []
    for k, title in (("real", "Real conversations (11)"), ("syn", "Synthetic (8)")):
        rows.append(rf"\multicolumn{{8}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        rows += [line(r"\quad " + t, both(f"sf-{k}-{w}")) for w, t in (("under-32", "under 32K"), ("from-32", "32K to 64K"), ("from-64", "64K to 128K"), ("from-128", "128K to 256K"), ("from-256", "256K to 512K"), ("over-512", "over 512K"))
                 if f"sf-{k}-{w}-n" in plain]
    out["so_far"] = grid("@{}lrrrrlrr@{}", r"Tokens read when asked & Questions & ICE & Vector & Long & ICE minus vector (points) & ICE & Vector", rows, above)
    rows = [line(SHOWN.get(h, h), [R(f"qb-{h.lower()}-{x}") for x in ("entries", "agreed", "keptbycode", "rejectedbycode", "droppedinreview")] + [R(f"uh-{h.lower()}-fam")]) for h in (*SIX, *PRIV)]
    out["building"] = grid("lrrrrrr", r"History & Facts recorded & Both writers agree & Questions passed & Rejected & Dropped in review & Asked here", rows)
    rows = []
    for k, title in (("six", "Six people"), ("priv", "The author's"), ("syn", "Synthetic")):
        rows.append(rf"\multicolumn{{7}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        rows += [line(r"\quad " + NAME[x], [c for g in ("all", "part", "none") for c in ((R(f"rf-{k}-{x}-{g}-n"), R(f"rf-{k}-{x}-{g}")) if f"rf-{k}-{x}-{g}-n" in plain else ("--", "--"))], x == "ice")
                 for x in ("ice", "vector", "amem", "mem0", "graphiti") if f"rf-{k}-{x}-all-n" in plain]
    out["right_when_found"] = grid("@{}lrrrrrr@{}", "System" + r" & Answers & Right (\%)" * 3, rows,
                                   [r" & \multicolumn{2}{c}{All found} & \multicolumn{2}{c}{Some found} & \multicolumn{2}{c}{None found} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(l){6-7}"])
    rows = [line("LSREP, synthetic, plain vector", [R("da-syn-vector-undated"), R("da-syn-vector-dated"), f"{R('da-syn-vector-diff')} {R('da-syn-vector-ci')}"]),
            line("LSREP, synthetic, long context", [R("da-syn-long-undated"), R("da-syn-long-dated"), f"{R('da-syn-long-diff')} {R('da-syn-long-ci')}"]),
            line("LSREP, author's, plain vector", [R("da-priv-vector-undated"), R("da-priv-vector-dated"), f"{R('da-priv-vector-diff')} {R('da-priv-vector-ci')}"]),
            line("LSREP, author's, long context", [R("da-priv-long-undated"), R("da-priv-long-dated"), f"{R('da-priv-long-diff')} {R('da-priv-long-ci')}"]),
            line("LongMemEval-S, plain vector", [R("lmev-undated"), R("lmev-dated"), f"{R('sm-datelme-diff')} {R('sm-datelme-ci')}"]),
            line("LoCoMo, J, plain vector at 2K", [R("lcv-undated-j"), R("lcv-dated-j"), f"{R('sm-dateloco-diff')} {R('sm-dateloco-ci')}"])]
    out["dates"] = grid("lrrl", r"Baseline & No dates (\%) & With dates (\%) & Change (points)", rows)
    rows = []
    for title, hs in (("Six people", SIX), ("The author's", PRIV), ("Synthetic", SYN)):
        rows.append(rf"\multicolumn{{6}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        rows += [line(r"\quad " + SHOWN.get(h, h), [R(f"uh-{h.lower()}-n"), *ice_first(best([f"uh-{h.lower()}-{s}" for s in ("ice", "vector", "long")])),
                                      f"{R(f'uh-{h.lower()}-gap')} {R(f'uh-{h.lower()}-gapci')}"]) for h in hs]
    out["full_by_history"] = grid("@{}lrrrrl@{}", r"History & Questions & \OursCell ICE & Plain vector & Long context & ICE minus plain vector (points)", rows,
                                  [r" & & \multicolumn{3}{c}{ACC (\%)} & \\", r"\cmidrule(lr){3-5}"])
    rows = []
    label = {"fact_recall": "fact recall", "procedure_advice": "procedures and advice", "temporal": "time", "multi_hop": "several facts together", "messy_variant": "messy wording",
             "cumulative": "a thread over time", "aggregation": "counting and listing", "preference": "preferences", "update": "changed facts", "negative": "never said",
             "attribution": "who said it", "hypothetical": "only supposed"}
    for k, title in (("six", "Six people"), ("priv", "The author's"), ("syn", "Synthetic")):
        rows.append(rf"\multicolumn{{5}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        rows += [line(r"\quad " + label[t], [R(f"ut-{k}-{t}-n"), *ice_first(best([f"ut-{k}-{t}-{s}" for s in ("ice", "vector", "long")]))])
                 for t in (*TYPES, "attribution", "hypothetical") if f"ut-{k}-{t}-n" in plain]
    out["full_by_type"] = grid("@{}lrrrr@{}", r"Question & Asked (count) & \OursCell ICE (\%) & Plain vector (\%) & Long context (\%)", rows)
    if "su-six-ice-estimate" in plain:
        rows = []
        for k, name in (("six", "Six people"), ("priv", "The author's"), ("syn", "Synthetic"), ("all", "All 19 histories")):
            rows.append(rf"\multicolumn{{5}}{{@{{}}l}}{{\emph{{{name}}}}} \\")
            rows += [line(r"\quad " + NAME[s], [R(f"su-{k}-{s}-{x}") for x in ("judged", "safe", "estimate", "core")], s == "ice")
                     for s in ("ice", "vector", "long", "mem0") if f"su-{k}-{s}-judged" in plain and (k, s) != ("syn", "mem0")]
        out["sca_full"] = grid("@{}lrrrr@{}", r"System & Every flag real (\%) & Flags checked by rule (\%) & Estimate (\%) & No flag real (\%)", rows)
    out.update(evaluation_tables(R, line))
    out["fig_four_points"] = figure(plain)
    out["fig_evidence_points"] = evidence_figure(plain)
    out["fig_bins"] = bins_figure(plain)
    out["fig_gap"] = gap_figure(plain)
    return out


STYLE = {"ice": "blue!60!black, mark=*", "vector": "orange!80!black, mark=square*", "long": "red!70!black, dashed, mark=triangle*", "mem0": "gray!80!black, dotted, mark=o",
         "amem": "green!45!black, mark=diamond*", "graphiti": "violet!70!black, dashdotted, mark=x"}


def figure(plain):
    """The questions introduced by the 25% point, asked again at every later point: real conversations and synthetic."""
    out = [r"\begin{tikzpicture}\begin{groupplot}[group style={group size=2 by 1, horizontal sep=1.1cm}, width=0.5\linewidth, height=4.8cm, ymin=0, ymax=100, "
           r"xtick={1,2,3,4}, xticklabels={25\%,50\%,75\%,100\%}, tick label style={font=\scriptsize}, title style={font=\small}, label style={font=\scriptsize}, "
           r"xlabel={Share of the history read}, grid=major, grid style={gray!20}, legend style={font=\scriptsize, at={(-0.12,-0.32)}, anchor=north, draw=none, legend columns=3, column sep=4pt}]"]
    for i, (k, title) in enumerate((("real", "Real conversations (11)"), ("syn", "Synthetic (8)"))):
        out.append(rf"\nextgroupplot[title={{{title}}}" + (r", ylabel={ACC (\%)}" if not i else "") + "]")
        for s in ("ice", "vector", "long"):
            pts = " ".join(f"({x + 1},{plain[f'fo-{k}-{s}-{p}']})" for x, p in enumerate(POINTS))
            out.append(rf"\addplot[{STYLE[s]}, thick] coordinates {{{pts}}};" + (rf"\addlegendentry{{{NAME[s]}}}" if i else ""))
    return "\n".join(out + [r"\end{groupplot}\end{tikzpicture}"])


def evidence_figure(plain):
    """Evidence found on the questions of the 25% point, asked again at every later point: the systems that return passages, Mem0, A-Mem and Graphiti included."""
    out = [r"\begin{tikzpicture}\begin{groupplot}[group style={group size=2 by 1, horizontal sep=1.1cm}, width=0.5\linewidth, height=4.8cm, ymin=0, ymax=100, "
           r"xtick={1,2,3,4}, xticklabels={25\%,50\%,75\%,100\%}, tick label style={font=\scriptsize}, title style={font=\small}, label style={font=\scriptsize}, "
           r"xlabel={Share of the history read}, grid=major, grid style={gray!20}, legend style={font=\scriptsize, at={(-0.12,-0.32)}, anchor=north, draw=none, legend columns=5, column sep=4pt}]"]
    for i, (k, title) in enumerate((("real", "Real conversations (11)"), ("syn", "Synthetic (8)"))):
        out.append(rf"\nextgroupplot[title={{{title}}}" + (r", ylabel={Evidence found (\%)}" if not i else "") + "]")
        for s in ("ice", "vector", "amem", "mem0", "graphiti"):
            pts = " ".join(f"({x + 1},{plain[f'eq-{k}-{s}-{p}']})" for x, p in enumerate(POINTS))
            out.append(rf"\addplot[{STYLE[s]}, thick] coordinates {{{pts}}};" + (rf"\addlegendentry{{{NAME[s]}}}" if i else ""))
    return "\n".join(out + [r"\end{groupplot}\end{tikzpicture}"])


GAP = (("LongMemEval, 2K", "lmeb-2k"), ("LongMemEval", "lmeb-own"), ("Synthetic", "ud-syn-all-vector"), ("Synthetic, 2K", "s2-syn-dated"),
       ("Real, the user's words", "sp-real-user-vector-gap"), ("LoCoMo, J, 2K", "lcp"), ("Six people", "ud-six-all-vector"), ("The author's", "ud-priv-all-vector"),
       ("Real, the assistant's words", "sp-real-assistant-vector-gap"), ("The author's, 2K", "s2-priv-dated"))


def gap_figure(plain):
    """ICE minus plain vector search with dates, on ten tests: one gap, the same two systems."""
    num = lambda s: float(s.replace("$-$", "-").replace("+", "").replace("{,}", ""))
    out, rows = [], []
    for label, key in GAP:
        gap = key.endswith("-gap")
        at, ci = num(plain[key if gap else key + "-diff"]), plain[key + "ci" if gap else key + "-ci"]
        rows.append((label, at, *(num(x) for x in ci.strip("[]").split(", "))))
    rows.sort(key=lambda r: -r[1])
    y = {label: i + 1 for i, (label, *_) in enumerate(rows)}
    out = [r"\begin{tikzpicture}\begin{axis}[width=0.66\linewidth, height=6.4cm, xmin=-22, xmax=32, ymin=0.4, ymax=" + f"{len(rows) + 0.6}, ytick={{{','.join(str(i + 1) for i in range(len(rows)))}}}, "
           + "yticklabels={" + ",".join("{" + r[0] + "}" for r in rows) + r"}, tick label style={font=\scriptsize}, label style={font=\scriptsize}, xlabel={ICE minus plain vector search (points)}, "
           r"xmajorgrids, grid style={gray!20}, extra x ticks={0}, extra x tick labels={}, extra x tick style={grid style={black!60}}]"]
    for firm, style in ((True, "blue!60!black, mark=*"), (False, "gray, mark=o")):
        pts = " ".join(f"({at},{y[label]}) -= ({at - lo:.1f},0) += ({hi - at:.1f},0)" for label, at, lo, hi in rows if (lo > 0 or hi < 0) == firm)
        out.append(rf"\addplot[only marks, {style}, error bars/.cd, x dir=both, x explicit] coordinates {{{pts}}};")
    return "\n".join(out + [r"\end{axis}\end{tikzpicture}"])


def bins_figure(plain):
    """ACC by how far back the evidence is: real conversations and synthetic."""
    out = [r"\begin{tikzpicture}\begin{groupplot}[group style={group size=2 by 1, horizontal sep=1.1cm}, width=0.5\linewidth, height=4.8cm, ymin=0, ymax=100, "
           r"tick label style={font=\scriptsize}, title style={font=\small}, label style={font=\scriptsize}, xlabel={Tokens back to the evidence}, "
           r"grid=major, grid style={gray!20}, legend style={font=\scriptsize, at={(-0.12,-0.32)}, anchor=north, draw=none, legend columns=3, column sep=4pt}]"]
    ticks = {"lt32": r"$<$32K", "32to128": "32--128K", "128to512": "128--512K", "gt512": r"$>$512K"}
    for i, (k, title) in enumerate((("real", "Real conversations (11)"), ("syn", "Synthetic (8)"))):
        have = [b for b in BINS if f"bin-{k}-{b}-n" in plain]
        out.append(rf"\nextgroupplot[title={{{title}}}, xmin=0.7, xmax=4.3, xtick={{{','.join(str(x + 1) for x in range(len(have)))}}}, "
                   rf"xticklabels={{{','.join('{' + ticks[b] + '}' for b in have)}}}" + (r", ylabel={ACC (\%)}" if not i else "") + "]")
        for s in ("ice", "vector", "long"):
            pts = " ".join(f"({x + 1},{plain[f'bin-{k}-{b}-{s}']})" for x, b in enumerate(have))
            out.append(rf"\addplot[{STYLE[s]}, thick] coordinates {{{pts}}};" + (rf"\addlegendentry{{{NAME[s]}}}" if i else ""))
    return "\n".join(out + [r"\end{groupplot}\end{tikzpicture}"])
