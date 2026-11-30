#!/usr/bin/env python3
"""Estimation tables of the website, written from the published estimates of the estimation package.

    python estimation/website/build_estimate_pages.py                    # fill the tables of the pages
    python estimation/website/build_estimate_pages.py --sync PROJECT     # first refresh the package copies from a project folder

Source of every number: estimation/package/<stage>/<model>/model/reference_estimates.csv (coefficient, robust standard
error, p-value, LL(0), LL at the estimates, N, K) and estimation/website/estimation_fit.csv (hold-out fit, from the
statistical checks of each model). The car-ownership licence stage reads its two output tables.

The pages (docs/calibration-validation/estimates/*.md, docs/calibration-validation/estimation.md) hold the text; this
script replaces what stands between `<!-- est:STAGE/MODEL -->` and `<!-- /est -->` (fit line, table, fit note) and
between `<!-- est:overview -->` and `<!-- /est -->` (the table of all models). Nothing else on a page is touched.

--sync PROJECT copies, for the models listed in MODELS, model/*.{py,csv,md} (not the data-preparation scripts of input/code) from
PROJECT/<SILO|TOMO>/estimation/<model>/ and rewrites estimation/website/estimation_fit.csv. Files with a user path
are reported and not copied. Models listed in PENDING are not synced and get no numbers.
"""
import argparse, csv, glob, json, math, os, re, sys

HOME = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PKG = f"{HOME}/estimation/package"
DOCS = f"{HOME}/docs/calibration-validation"
FIT = f"{HOME}/estimation/website/estimation_fit.csv"

# model -> (short name of the overview table, alternatives, unit of the hold-out log-likelihood, table layout)
MODELS = {
    "SILO/01_residential_puma": ("Residential location: PUMA", "97", "mover", "long"),
    "SILO/02_residential_dwelling": ("Residential location: dwelling", "30 sampled", "mover", "long"),
    "SILO/04_car_ownership_rts": ("Car ownership", "4", "household", "cars"),
    "SILO/05_workplace_choice": ("Workplace", "100 sampled", "worker", "long"),
    "SILO/06_school_location_K8": ("School location: K–8", "1,144 zones", "student", "long"),
    "SILO/07_school_location_high_school": ("School location: high school", "719 zones", "student", "long"),
    "SILO/08_school_location_college": ("School location: college", "141 zones", "student", "long"),
    "TOMO/01_primary_destination_pooled": ("Main activity, four purposes (pooled)", "1,588 zones", "record", "pooled"),
    "TOMO/02_stop_shopping": ("Stop: shopping", "1,588 zones", "record", "long"),
    "TOMO/03_stop_recreation": ("Stop: recreation", "1,588 zones", "record", "long"),
    "TOMO/04_stop_accompanying": ("Stop: accompanying", "1,588 zones", "record", "long"),
    "TOMO/05_stop_other": ("Stop: other errands", "1,588 zones", "record", "long"),
    "TOMO/06_outing_first_stop_destination": ("Outing from the workplace: first stop", "1,588 zones", "record", "long"),
    "TOMO/07_work_business_usual_workplace": ("Work business: usual-workplace workers", "1,588 zones", "record", "long"),
    "TOMO/08_work_business_other_persons": ("Work business: other persons", "1,588 zones", "record", "long"),
    "TOMO/09_work_trips_home_workers": ("Work trips of home workers", "1,588 zones", "record", "long"),
    "TOMO/10_school_daycare_without_record_pooled": ("School without record; daycare (pooled)", "1,588 zones", "record", "pooled"),
    "TOMO/11_outing_generation": ("Outing from the workplace", "2", "episode", "long"),
    "TOMO/12_outing_mode": ("Mode of the outing", "2", "outing", "long"),
    "TOMO/13_return_home": ("Return home", "2", "pair", "long"),
}
# models that are being re-specified: listed in the overview without numbers
PENDING = ["Tour mode: work (6)", "Tour mode: school (6)", "Tour mode: shopping (6)", "Tour mode: other (6)",
           "Joint shopping tours", "Joint recreation and other tours", "Legs of transit tours (5)"]
GROUPS = [("Land use and workplace", "SILO/01", "SILO/05"), ("Schools (full choice set)", "SILO/06", "SILO/08"),
          ("TOMO: locations", "TOMO/01", "TOMO/10"), ("TOMO: tour formation", "TOMO/11", "TOMO/13")]
STAT = {"N", "K", "LL0", "LL(0)", "LL(0) (overview table)", "LL_beta", "LL(beta)"}
PURPOSE = {"shared": "All purposes", "SHOPPING": "Shopping", "RECREATION": "Recreation", "ACCOMPANY": "Accompanying", "OTHER": "Other",
           "S+R+O": "Shopping, recreation and other", "S+O": "Shopping and other", "N+D": "School and daycare",
           "l02_nonstud": "School", "l01_daycare": "Daycare"}
CAR_LABEL = {"asc": "Constant", "constant": "Constant", "workers": "Workers", "p16_2": "Persons aged 16+: 2", "p16_3": "Persons aged 16+: 3",
             "p16_4p": "Persons aged 16+: 4 or more", "children": "Children under 16", "single_person": "Single-person household",
             "age10": "Age of the oldest member ((age − 45) / 10)", "age10_sq": "Age of the oldest member, squared",
             "inc_lt25": "Ln income, slope under \\$25k", "inc_25_50": "Ln income, slope \\$25–50k", "inc_50_100": "Ln income, slope \\$50–100k",
             "inc_gt100": "Ln income, slope above \\$100k", "sfd": "Single-family detached dwelling", "multifamily": "Multi-family dwelling",
             "ln_density": "Ln dwelling density of the PUMA (centred)", "acc_gain": "Accessibility gained from a car",
             "inc_x_dens": "Ln income × ln density", "city": "Baltimore City",
             "lic0": "No licensed person aged 16+", "lic2": "Two licensed persons aged 16+", "lic3p": "Three or more licensed persons aged 16+",
             "unlic16": "Persons aged 16+ without a licence"}


def f4(x):
    return f"{x:.4f}".replace("-", "−")


def f1(x):
    return f"{x:,.1f}".replace("-", "−")


def f3(x):
    return f"{x:.3f}".replace("-", "−")


def pval(p):
    if p is None:
        return None
    if isinstance(p, str):
        p = p.strip()
        if p == "":
            return None
        if p.startswith("<"):
            return 0.0005
    try:
        p = float(p)
    except ValueError:
        return None
    return None if math.isnan(p) else p


def stars(p):
    return "" if p is None else "\\*\\*\\*" if p < 0.01 else "\\*\\*" if p < 0.05 else "\\*" if p < 0.10 else ""


def ptxt(p):
    return "" if p is None else "<0.001" if p < 0.001 else f"{p:.3f}"


def clean(s):
    s = (s or "").replace("--", "–").replace("\\,", " ").replace("\\%", "%").replace("$^2$", "²").replace("$>$", ">").replace("$<$", "<")
    s = s.replace("$\\times$", "×").replace("$\\mu_p$", "μ").replace("$p$", "p").replace("\\ge", "≥").replace("\\le", "≤")
    s = re.sub(r"(?<=\d)-(?=\d)", "–", s).replace(" x ", " × ").replace("$", "\\$")
    s = " ".join(s.split()).replace("km2)", "km²)")
    return s[:1].upper() + s[1:]


def read_reference(model):
    rows, stat = [], {}
    with open(f"{PKG}/{model}/model/reference_estimates.csv", newline="") as f:
        for r in csv.DictReader(f):
            name = (r.get("parameter") or "").strip()
            art = "article_coefficient" in r
            val = r.get("article_coefficient") if art else r.get("coefficient")
            if name in STAT:
                key = {"LL(0)": "LL0", "LL(0) (overview table)": "LL0", "LL(beta)": "LL", "LL_beta": "LL"}.get(name, name)
                stat[key] = float(val)
                continue
            if not name or (r.get("note") or "") == "model statistic" or val in (None, ""):
                continue
            se = r.get("article_robust_se") if art else r.get("robust_se")
            p = next((r[k] for k in ("article_p", "p", "p_value") if r.get(k) not in (None, "")), None)
            rows.append(dict(name=name, label=clean(r.get("article_label") or name), group=clean(r.get("article_section") or r.get("article_group") or ""),
                             project=r.get("project_name") or "", c=float(val), se=float(se) if se not in (None, "") else None, p=pval(p)))
    return rows, stat


def read_fit():
    with open(FIT, newline="") as f:
        return {r["model"]: r for r in csv.DictReader(f)}


def long_table(rows):
    out, last = ["| Variable | Coefficient | Robust s.e. | p |", "|---|---:|---:|---:|"], None
    for r in rows:
        if r["group"] and r["group"] != last:
            out.append(f"| ***{r['group']}*** |  |  |  |"); last = r["group"]
        out.append(f"| {r['label']} | {f4(r['c'])}{stars(r['p'])} | {f4(r['se']) if r['se'] is not None else 'fixed'} | {ptxt(r['p'])} |")
    return "\n".join(out)


def cell(c, se, p):
    return f"{f4(c)}{stars(p)}<br><span class='se'>({f4(se)})</span>" if se is not None else f4(c)


def wide_table(recs, cols):
    """recs: (group, row label, column, cell). One row per label, one column per alternative or purpose."""
    cols = [c for c in cols if any(r[2] == c for r in recs)]
    out, last, seen = ["| Variable | " + " | ".join(cols) + " |", "|---|" + "---:|" * len(cols)], None, []
    for g, lab, _, _ in recs:
        if (g, lab) not in seen:
            seen.append((g, lab))
    for g, lab in seen:
        if g and g != last:
            out.append(f"| ***{g}*** |" + "  |" * len(cols)); last = g
        cells = {c: v for gg, ll, c, v in recs if (gg, ll) == (g, lab)}
        out.append(f"| {lab} | " + " | ".join(cells.get(c, "") for c in cols) + " |")
    return "\n".join(out)


def pooled_table(rows):
    """pooled models: one long table, the terms of each purpose under their own headings (shared terms first)"""
    order = list(dict.fromkeys(PURPOSE.values()))
    recs = []
    for i, r in enumerate(rows):
        a, _, b = r["project"].partition("|")
        scale = a == "scale" or b == "scale"
        pur = PURPOSE.get(b if a == "scale" else a, (b if a == "scale" else a).capitalize())
        lab = "Scale μ (p against 1)" if scale else r["label"].replace(" (shared)", "")
        recs.append((order.index(pur) if pur in order else 99, i, dict(r, label=lab, group=f"{pur}: {'scale' if scale else r['group'][:1].lower() + r['group'][1:]}")))
    return long_table([r for _, _, r in sorted(recs, key=lambda x: (x[0], x[1]))])


def p_from_t(t):
    return math.erfc(abs(t) / math.sqrt(2))


def cars_block(model):
    d = f"{PKG}/{model}/output"
    fit = next(csv.DictReader(open(f"{d}/fit.csv")))
    alt = {"1": "One car", "2": "Two cars", "3": "Three or more cars"}
    recs = []
    for r in csv.DictReader(open(f"{d}/stage1_acs_estimates.csv")):
        recs.append(("", CAR_LABEL.get(r["variable"], r["variable"]), alt[r["alternative"]], cell(float(r["value"]), float(r["robust_se"]), p_from_t(float(r["t"])))))
    t1 = "<div class=\"modetab\" markdown>\n\n" + wide_table(recs, list(alt.values())) + "\n\n</div>"
    recs, mu = [], None
    for r in csv.DictReader(open(f"{d}/stage2_survey_estimates.csv")):
        name, _, a = r["parameter"].partition(" | ")
        if name.startswith("mu ="):
            mu = (float(r["value"]), float(r["robust_se"]))
            continue
        if name.startswith("ln mu"):
            continue
        c = cell(float(r["value"]), float(r["robust_se"]), p_from_t(float(r["t"])))
        for col in (["Two cars", "Three or more cars"] if a == "2 and 3+ cars" else [{"1 car": "One car", "2 cars": "Two cars", "3+ cars": "Three or more cars"}[a]]):
            recs.append(("", CAR_LABEL.get(name, name), col, c))
    t2 = "<div class=\"modetab\" markdown>\n\n" + wide_table(recs, list(alt.values())) + "\n\n</div>"
    n1, k1, ll1 = int(fit["stage1_N"]), int(fit["stage1_K"]), float(fit["stage1_LL"])
    n, k, ll, nh, llh = int(fit["N"]), int(fit["K"]), float(fit["LL"]), int(fit["N_holdout"]), float(fit["LL_holdout"])
    return (f"**Stage 1: household and location terms (ACS PUMS).**\n\n<div class=\"estfit\"><span>N = {n1:,}</span><span>K = {k1}</span>"
            f"<span>LL(β̂) = {f1(ll1)}</span></div>\n\n{t1}\n\n"
            f"**Stage 2: licence terms (travel survey), stage 1 utility with one scale.**\n\n<div class=\"estfit\"><span>N = {n:,}</span><span>K = {k}</span>"
            f"<span>LL(β̂) = {f1(ll)}</span><span>ρ² = {float(fit['rho2']):.3f}</span><span>Hold-out: LL per household {f3(llh / nh)}</span></div>\n\n{t2}\n\n"
            f"<p class='estnote'>Cells: coefficient (robust standard error); no car is the reference alternative. Stage 2: scale of the stage 1 "
            f"utility μ = {f3(mu[0])} ({f3(mu[1])}); households without a licensed person have one coefficient for two and for three or more cars. "
            f"LL with constants only = {f1(float(fit['LL_constants']))}; LL with the stage 1 model alone = {f1(float(fit['LL_acs_model_alone']))}; "
            f"hold-out half ({nh:,} households): LL = {f1(llh)}.</p>")


def rho_bar(st):
    return 1 - (st["LL"] - st["K"]) / st["LL0"] if st.get("LL0") else None


def block(model, fit):
    name, alts, unit, layout = MODELS[model]
    if layout == "cars":
        return cars_block(model)
    rows, st = read_reference(model)
    fr = fit.get(model, {})
    rb = rho_bar(st)
    hold = f"<span>Hold-out: LL per {unit} {f3(float(fr['LL_holdout_per_obs']))}</span>" if fr.get("LL_holdout_per_obs") else ""
    head = (f"<div class=\"estfit\"><span>N = {int(st['N']):,}</span><span>K = {int(st['K'])}</span><span>LL(β̂) = {f1(st['LL'])}</span>"
            + (f"<span>ρ̄² = {rb:.3f}</span>" if rb is not None else "") + hold + "</div>")
    table = pooled_table(rows) if layout == "pooled" else long_table(rows)
    note = f"Observations: {int(st['N']):,}; alternatives: {alts}; parameters: {int(st['K'])}."
    if st.get("LL0"):
        note += f" LL(0) = {f1(st['LL0'])}; LL(β̂) = {f1(st['LL'])}."
    if fr.get("N_holdout"):
        note += f" Hold-out sample: {int(float(fr['N_holdout'])):,} {unit}s, LL per {unit} {f3(float(fr['LL_holdout_per_obs']))}" + \
                (f" (estimation sample {f3(float(fr['LL_per_obs']))})." if fr.get("comparable") == "1" else " (evaluated on the full choice set).")
    return f"{head}\n\n{table}\n\n<p class='estnote'>{note}</p>"


def overview(fit):
    out = ["| Model (alternatives) | \\(N\\) | \\(K\\) | LL | \\(\\bar\\rho^2\\) | Hold-out LL per observation |", "|---|---:|---:|---:|---:|---:|"]
    keys = list(MODELS)
    for title, a, b in GROUPS:
        out.append(f"| ***{title}*** | | | | | |")
        i0 = next(i for i, m in enumerate(keys) if m.startswith(a)); i1 = next(i for i, m in enumerate(keys) if m.startswith(b))
        for m in keys[i0:i1 + 1]:
            name, alts, unit, layout = MODELS[m]
            if layout == "cars":
                f = next(csv.DictReader(open(f"{PKG}/{m}/output/fit.csv")))
                out.append(f"| {name} ({alts}): household terms, ACS | {int(f['stage1_N']):,} | {f['stage1_K']} | {f1(float(f['stage1_LL']))} | | |")
                out.append(f"| {name} ({alts}): licence terms, survey | {int(f['N']):,} | {f['K']} | {f1(float(f['LL']))} | | {f3(float(f['LL_holdout']) / int(f['N_holdout']))} |")
                continue
            _, st = read_reference(m); fr = fit.get(m, {}); rb = rho_bar(st)
            out.append(f"| {name} ({alts}) | {int(st['N']):,} | {int(st['K'])} | {f1(st['LL'])} | {f'{rb:.3f}' if rb is not None else ''} | "
                       f"{f3(float(fr['LL_holdout_per_obs'])) if fr.get('LL_holdout_per_obs') else ''} |")
    out.append("| ***TOMO: modes*** | | | | | |")
    out += [f"| {p} | | | | | with the final runs |" for p in PENDING]
    return "\n".join(out)


def fill_pages():
    fit = read_fit()
    pat = re.compile(r"(<!-- est:([\w/]+) -->\n).*?(\n<!-- /est -->)", re.S)
    done = set()
    for page in sorted(glob.glob(f"{DOCS}/estimates/*.md")) + [f"{DOCS}/estimation.md"]:
        txt = open(page).read()

        def rep(m):
            key = m.group(2); done.add(key)
            return m.group(1) + "\n" + (overview(fit) if key == "overview" else block(key, fit)) + "\n" + m.group(3)
        new = pat.sub(rep, txt)
        if new != txt:
            open(page, "w").write(new)
        print(f"{os.path.relpath(page, HOME)}: {len(pat.findall(txt))} blocks")
    missing = [m for m in MODELS if m not in done]
    if missing:
        print("models without a block on any page (hand-kept tables):", ", ".join(missing))


PROJECT_FOLDER = {"TOMO": "DAYMAP"}   # the project folder of the TOMO models keeps its working name


def sync(project):
    bad, copied = [], 0
    rows = []
    for model in MODELS:
        stage, folder = model.split("/")
        src, dst = f"{project}/{PROJECT_FOLDER.get(stage, stage)}/estimation/{folder}", f"{PKG}/{model}"
        if not os.path.isdir(src):
            sys.exit(f"missing in the project: {src}")
        pats = ["model/*.py", "model/*.csv", "model/*.md"] + (["output/*.csv"] if folder.endswith("_rts") else [])
        for pat in pats:
            for f in sorted(glob.glob(f"{src}/{pat}")):
                text = open(f, errors="replace").read().replace("/opt/homebrew/anaconda3/bin/python", "python")   # no machine paths
                if "/Users/" in text or re.search(r"[\w.]+@[\w.]+\.(edu|com|org)", text):
                    bad.append(os.path.relpath(f, project)); continue
                t = f"{dst}/{os.path.relpath(f, src)}"
                os.makedirs(os.path.dirname(t), exist_ok=True)
                if not os.path.exists(t) or open(t, errors="replace").read() != text:
                    open(t, "w").write(text); copied += 1
        sc = f"{src}/output/stat_checks.json"
        if os.path.exists(sc):
            d = json.load(open(sc))
            rows.append(dict(model=model, N=d["N"], K=d["K"], LL=f"{d['LL']:.4f}", LL_per_obs=f"{d['LL_obs_estimation']:.6f}", N_holdout=d["N_holdout"],
                             LL_holdout_per_obs=f"{d['LL_obs_holdout']:.6f}", comparable=int(bool(d.get("holdout_comparable")))))
    os.makedirs(os.path.dirname(FIT), exist_ok=True)
    with open(FIT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"synced: {copied} files changed or new; fit rows: {len(rows)}")
    if bad:
        print("NOT copied (user path or address inside):"); [print("  ", b) for b in bad]
    for model in MODELS:   # the package copy must agree with the statistical checks it is shown with
        if MODELS[model][3] == "cars":
            continue
        _, st = read_reference(model); r = next(x for x in rows if x["model"] == model)
        if int(st["N"]) != int(r["N"]) or int(st["K"]) != int(r["K"]) or abs(st["LL"] - float(r["LL"])) > 0.06:
            print(f"CHECK {model}: reference N/K/LL {int(st['N'])}/{int(st['K'])}/{st['LL']:.1f} against checks {r['N']}/{r['K']}/{float(r['LL']):.1f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sync", metavar="PROJECT", help="project folder with SILO/estimation and DAYMAP/estimation")
    a = ap.parse_args()
    if a.sync:
        sync(os.path.abspath(os.path.expanduser(a.sync)))
    fill_pages()
