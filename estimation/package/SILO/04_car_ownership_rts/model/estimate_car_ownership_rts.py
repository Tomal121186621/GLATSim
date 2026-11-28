#!/usr/bin/env python3
"""Car ownership with licensed persons: the ACS model kept, licence terms estimated on the regional survey (2026-11-26, user decision).

Why: the ACS PUMS model (04_car_ownership) has no licence term because ACS does not ask for licences. In the forecast years cars were
redrawn without regard to licences and the survey's licence-car association was lost (Maryland persons 16+ in zero-car households:
57 % licensed in the 2016 base, 78 % in 2024; RTS 2017/18: 39 %), which gave DAYMAP too many unlicensed workers in car-owning households.

Two stages:
 1. ACS PUMS 2014-18 Maryland households, estimation sample of 04_car_ownership (91,348): the multinomial logit of 04 WITHOUT bedrooms
    (the survey does not record them), 0 cars = reference, own coefficients for 1, 2, 3+ cars: workers, persons 16+ = 2 / 3 / 4+,
    children, single person, age of the oldest member and its square, ln income in four pieces, single-family detached, multifamily,
    ln dwelling density of the PUMA, accessibility gain from a car, ln income x ln density, Baltimore City.  V_a = this utility.
 2. RTS 2017/18 Maryland households (survey-population input of DAYMAP: all members incl. imputed non-travellers; estimation half
    6,550, validation half 6,552 as hold-out; dwelling type and home PUMA from RTS_raw_flat_data.csv), V_a fixed:
        U_a = mu V_a + c_a + l0_a lic0 + l2_a lic2 + l3_a lic3p + u_a unlic16,     a = 1, 2, 3+ cars
    lic0 / lic2 / lic3p = 0, 2, 3 or more licensed persons 16+ in the household (reference 1; lic0 has one coefficient for 2 and 3+
    cars: no household without a licence holder owns 3+ cars in the estimation half), unlic16 = persons 16+ without a licence,
    mu = one scale on the ACS utility, c_a = constants. 15 parameters, unweighted maximum likelihood, robust (sandwich) s.e.
Why not everything on the survey: a model with all 59 parameters estimated on the survey (tested the same day: LL -4979.9, hold-out
-0.7347 per household) fits the survey area slightly better but does not transfer to the rest of the state: after one statewide
shift of the constants it gives 4.2 % zero-car households in Allegany County against 9.9 %, and needed constants down to -3 by
county. The hybrid needs one statewide shift (county zero-car gaps at most 2.3 points).
The survey has fewer zero-car households than ACS (5.0 % weighted against 8.7 %); the constants are therefore shifted to the ACS
shares of the base population afterwards (SILO/code/input_build/carmodel_1126/calibrate_car_constants.py).

    python estimate_car_ownership_rts.py
 -> ../input/data/{estimation,holdout}.csv, ../output/stage1_acs_estimates.csv, stage2_survey_estimates.csv, fit.csv,
    car_ownership_coefficients_licence.csv (alternative,variable,value in SILO's format: mu x ACS coefficient, the survey constants
    added to the constants, the licence terms; Baltimore City kept as variable 'city' for the calibration step)"""
import os, sys, numpy as np, pandas as pd, statsmodels.api as sm
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.realpath(__file__)); V = os.path.normpath(f"{HERE}/../../../.."); sys.dont_write_bytecode = True
sys.path.insert(0, f"{V}/SILO/estimation/04_car_ownership/input/code"); import s01_data as S1, s04_form as S4   # noqa: E402
MD = 5.485957407613654
PV = ["workers", "p16_2", "p16_3", "p16_4p", "children", "single_person", "age10", "age10_sq", "inc_lt25", "inc_25_50", "inc_50_100", "inc_gt100", "sfd", "multifamily",
      "ln_density", "acc_gain", "inc_x_dens", "city"]            # stage 1 (ACS)
LV = ["lic0", "lic2", "lic3p", "unlic16"]                                # stage 2 (survey)
VARS = PV + LV


def build(half, loc, raw):
    sp = f"{V}/DAYMAP/code/survey_pop/{half}"; pp = pd.read_csv(f"{sp}/pp.csv"); pm = pd.read_csv(f"{sp}/persons_map.csv"); hh = pd.read_csv(f"{sp}/hh.csv")
    pp["lic"] = pp.driversLicense.astype(str).str.lower().eq("true") & (pp.age >= 16)
    d = pd.DataFrame({"hhID": hh.id, "cars": hh.autos.clip(upper=3), "inc": hh.income.astype(float)}); m = lambda s: d.hhID.map(s).fillna(0).values
    d["workers"] = np.minimum(m(pp[pp.occupation == 1].groupby("hhID").size()), 6); d["adults16"] = m(pp[pp.age >= 16].groupby("hhID").size())
    d["children"] = np.minimum(m(pp[pp.age < 16].groupby("hhID").size()), 6); d["nlic"] = m(pp[pp.lic].groupby("hhID").size())
    d["single_person"] = (hh.hhSize.values == 1).astype(float); a = d.hhID.map(pp.groupby("hhID").age.max()).astype(float)
    d["age10"] = (a - 45) / 10; d["age10_sq"] = d.age10 ** 2
    h1 = pm.drop_duplicates("hhID").set_index("hhID"); d["household_id"] = d.hhID.map(h1.household_id); d["county"] = d.hhID.map(h1.county); d["w"] = d.hhID.map(h1.wthhfin)
    d["puma7"] = pd.to_numeric(d.household_id.map(raw.home_state_puma).astype(str).str.replace("_", ""), errors="coerce"); ht = d.household_id.map(raw.home_type)
    d["sfd"] = (ht == 1).astype(float); d["multifamily"] = (ht == 3).astype(float)
    d = d[(d.county // 1000 == 24) & d.puma7.isin(loc.index) & (d.adults16 > 0)].copy(); d["puma7"] = d.puma7.astype(int)
    d["ln_income"] = np.log(np.maximum(d.inc, 5000) / 50000); S4.pieces(d)
    grp = np.array(S1.GROUPS)[np.searchsorted(S1.INC_BOUNDS, d.inc.values, side="right")]
    d["acc_gain"] = [loc.at[p, f"acc_car_{q}"] - loc.at[p, f"acc_nocar_{q}"] for p, q in zip(d.puma7, grp)]
    d["ln_density"] = np.log(d.puma7.map(loc.dens).values); d["inc_x_dens"] = d.ln_income * (d.ln_density - MD)
    d["city"] = d.puma7.between(2400801, 2400805).astype(float)
    d["p16_2"] = (d.adults16 == 2).astype(float); d["p16_3"] = (d.adults16 == 3).astype(float); d["p16_4p"] = (d.adults16 >= 4).astype(float)
    d["lic0"] = (d.nlic == 0).astype(float); d["lic2"] = (d.nlic == 2).astype(float); d["lic3p"] = (d.nlic >= 3).astype(float); d["unlic16"] = np.maximum(d.adults16 - d.nlic, 0)
    return d.dropna(subset=VARS + ["cars"]).reset_index(drop=True)


def main():
    D = f"{HERE}/../input/data"; O = f"{HERE}/../output"; os.makedirs(O, exist_ok=True); pd.set_option("display.width", 220)
    # ---- stage 1: ACS
    P = pd.read_csv(f"{V}/SILO/estimation/04_car_ownership/input/data/estimation/car_ownership_estimation.csv", low_memory=False)
    r1 = sm.MNLogit(P.cars, sm.add_constant(P[PV])).fit(disp=0, maxiter=1000, method="bfgs", cov_type="HC0"); Bp = r1.params.values; n1 = ["asc"] + PV
    T1 = pd.DataFrame([dict(alternative=a + 1, variable=v, value=Bp[i, a], robust_se=r1.bse.values[i, a], t=Bp[i, a] / r1.bse.values[i, a]) for a in range(3) for i, v in enumerate(n1)])
    T1.to_csv(f"{O}/stage1_acs_estimates.csv", index=False)
    # ---- stage 2: survey
    loc = S1.puma_location()
    raw = pd.read_csv(f"{V}/DAYMAP/input/rts/RTS_raw_flat_data.csv", usecols=["household_id", "home_state_puma", "home_type"], low_memory=False).drop_duplicates("household_id").set_index("household_id")
    E, H = build("estimation", loc, raw), build("validation", loc, raw)
    cols = ["hhID", "household_id", "county", "puma7", "w", "cars", "nlic", "adults16"] + VARS
    E[cols].to_csv(f"{D}/estimation.csv", index=False); H[cols].to_csv(f"{D}/holdout.csv", index=False)
    def parts(d): return np.column_stack([np.zeros(len(d))] + [Bp[0, a] + d[PV].values @ Bp[1:, a] for a in range(3)]), d[LV].values, d.cars.values.astype(int)
    def unpack(th):
        b = th[4:].reshape(4, 3).copy(); b[0, 2] = b[0, 1]; return np.exp(th[0]), th[1:4], b
    def lli(th, off, X, y):
        mu, c, b = unpack(th); u = mu * off.copy(); u[:, 1:] += c + X @ b; u -= u.max(1, keepdims=True); return u[np.arange(len(y)), y] - np.log(np.exp(u).sum(1))
    free = [i for i in range(16) if i != 4 + 2]            # th[6] = lic0 for 3+ cars, tied to th[5]
    def full(x):
        th = np.zeros(16); th[free] = x; return th
    oe, Xe, ye = parts(E); oh, Xh, yh = parts(H)
    res = minimize(lambda x: -lli(full(x), oe, Xe, ye).sum(), np.zeros(15), method="BFGS", options=dict(gtol=1e-6, maxiter=2000)); x = res.x
    def scores(x, h=1e-5):
        G = np.zeros((len(ye), 15))
        for k in range(15):
            e = np.zeros(15); e[k] = h; G[:, k] = (lli(full(x + e), oe, Xe, ye) - lli(full(x - e), oe, Xe, ye)) / (2 * h)
        return G
    G = scores(x); Hs = np.zeros((15, 15)); h = 1e-4
    for k in range(15):
        e = np.zeros(15); e[k] = h; Hs[:, k] = (scores(x + e).sum(0) - scores(x - e).sum(0)) / (2 * h)
    Hs = (Hs + Hs.T) / 2; Hi = np.linalg.inv(-Hs); cov = Hi @ (G.T @ G) @ Hi; se = np.sqrt(np.diag(cov))
    mu, c, b = unpack(full(x)); llf = -res.fun; llh = float(lli(full(x), oh, Xh, yh).sum()); cnt = E.cars.value_counts(); llc = float((cnt * np.log(cnt / len(E))).sum())
    lab = ["ln mu (scale of the ACS utility)"] + [f"constant | {a}" for a in ("1 car", "2 cars", "3+ cars")] + [f"{v} | {a}" for v in LV for a in ("1 car", "2 cars", "3+ cars")]
    lab = [l for i, l in enumerate(lab) if i != 6]; lab[5] = "lic0 | 2 and 3+ cars"
    T2 = pd.DataFrame(dict(parameter=lab, value=x, robust_se=se, t=x / se)); T2.loc[len(T2)] = ["mu = exp(ln mu)", mu, mu * se[0], np.nan]; T2.to_csv(f"{O}/stage2_survey_estimates.csv", index=False)
    ll0 = float(lli(np.zeros(16), oe, Xe, ye).sum())
    pd.DataFrame([dict(stage1_N=len(P), stage1_K=Bp.size, stage1_LL=r1.llf, N=len(E), K=15, LL_constants=llc, LL_acs_model_alone=ll0, LL=llf, rho2=1 - llf / llc, BIC=2 * -llf + 15 * np.log(len(E)),
                       N_holdout=len(H), LL_holdout=llh, LL_per_obs=llf / len(E), LL_holdout_per_obs=llh / len(H), converged=bool(res.success or np.abs(res.jac).max() < 1e-2))]).to_csv(f"{O}/fit.csv", index=False)
    C = [dict(alternative=0, variable="ln_density_centre", value=MD)]
    for a in range(3):
        C.append(dict(alternative=a + 1, variable="asc", value=mu * Bp[0, a] + c[a]))
        C += [dict(alternative=a + 1, variable=v, value=mu * Bp[i + 1, a]) for i, v in enumerate(PV)] + [dict(alternative=a + 1, variable=v, value=b[i, a]) for i, v in enumerate(LV)]
    pd.DataFrame(C).to_csv(f"{O}/car_ownership_coefficients_licence.csv", index=False)
    print(pd.read_csv(f"{O}/fit.csv").round(4).T.to_string()); print(T2.round(3).to_string(index=False))
    Cf = pd.DataFrame(C[1:])
    def prob(d):
        u = np.zeros((len(d), 4))
        for a in (1, 2, 3):
            k = Cf[Cf.alternative == a].set_index("variable").value; u[:, a] = k["asc"] + d[VARS].values @ k[VARS].values
        e = np.exp(u - u.max(1, keepdims=True)); return e / e.sum(1, keepdims=True)
    for nm, d in [("estimation", E), ("hold-out", H)]:
        p = prob(d); print(nm, "shares 0/1/2/3+ observed", (d.cars.value_counts(normalize=True).sort_index() * 100).round(1).tolist(), "predicted", (p.mean(0) * 100).round(1).tolist())
        g = d.assign(p0=p[:, 0]).groupby(d.nlic.clip(upper=3)); print("   zero-car share by licensed persons: observed", (g.apply(lambda x: (x.cars == 0).mean()) * 100).round(1).tolist(), "predicted", (g.p0.mean() * 100).round(1).tolist())


if __name__ == "__main__":
    main()
