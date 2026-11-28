#!/usr/bin/env python3
"""DAYMAP weekly plans -> MATSim population of the Baltimore study area (stage 3 -> stage 4 bridge of the integrated loop).

Port of the earlier converter (the converter of the earlier chain) with the paths as arguments, so that it runs on any
chain year.  The method: (1) one representative weekday per person (representative_day.single_day_legs: MONDAY for every person since the
second pass of stage 3, 2026-10-22, representative_day.REP_DAY; a person without legs on Monday gets a home-only plan; the first pass took
the first complete Mon-Fri home-to-home chain); (2) MITO-style subarea cut: tours are intra / inflow / outflow / external-external by the BMR zone list, persons
with only external-external tours are dropped; (3) activities outside the BMR are anchored at a cordon gateway (count station on
the cordon, chosen along the person's path, capped at the crossing's resident-share budget); (4) homes are placed on OSM residential
buildings, other activities on OSM points of interest of the matching category inside their zone; (5) person attributes from the
SILO household and person files of the same year.

Differences to the earlier script, stated: SILO column names of the rebuilt chain (hhID); EDUCATION activities keep their own
type (the MATSim runner scores "education"; the old script folded it into "other" because its runner did not); the 18 % work-from-home
lever is OFF by default (DAYMAP now samples daily work attendance in the model, wfh.attendance.file) and the gateway budget is
scaled by --expansion (1/sample) instead of a fixed 10.

Usage: python pipeline/activities_to_matsim.py --activities A.csv --legs L.csv --pp pp_Y.csv --hh hh_Y.csv --out population.xml.gz
                             [--expansion 10] [--wfh-pct 0] [--seed 20260707] [--residents-only]
--activities / --legs may also be the parquet files of the final DAYMAP runs (activities_full.parquet / legs_full.parquet, all columns
as text, same column names as the CSV).  hhIncome: the SILO household file has no income column in the rebuilt chain, so the household
income is the sum over ALL members of the household in the person file, as DAYMAP computes it (12 x sum of int(annual)/12, integer
arithmetic of MarylandDataReaderManager + MarylandTourNestedModeChoice).
--residents-only (2026-11-02, validation study): only persons whose home zone is in the BMR are kept (inflow persons = non-residents are
dropped, as are external-external persons); the cordon gateways are switched off (no snapping to count stations, no count-derived
budgets): activities of residents outside the BMR keep their DAYMAP coordinates.
--no-gateways (2026-11-02, the definition used for the validation runs): "residents only" means no synthetic or fitted traffic (no cordon
gateways, external-external fills or copied background), not fewer chain persons: every SILO/DAYMAP person with a tour touching the BMR is
kept (intra, inflow, outflow; external-external persons dropped as before), the gateways and the count-derived inflow cap are off, and
activities outside the BMR keep their DAYMAP coordinates (MATSim attaches them to the nearest network link, i.e. at the network edge).
--cut activity (2026-11-26; default tour = the rule above): a person is kept when ANY activity of the day (a stop or an outing stop
included) is in the BMR; before, a person who lives and has the main activity of every tour outside was dropped even with a stop in
the region.  --through (with --cut activity): persons without an activity in the BMR are kept when a car-driver trip of the day
between two zones outside the BMR crosses the region on the straight line between the zone points (person flow "through").
--edge-attach (2026-11-26, with --no-gateways; needs --network): where an activity outside the BMR goes on the road network.
  * zone with roads of the network inside it (the network covers Maryland within its bounding box, more than the BMR): a random
    point on a local street of the zone (uniform over the street length; homes: one point per household), instead of the zone point
    for every activity of the zone;
  * zone beyond the network (no road of the network in it): the activity keeps the zone point as coordinate (the transit router
    uses it) and gets link = the boundary crossing of a major road.  Crossings = the links where a motorway, trunk or primary road
    of the network ends within --attach-belt (10 km) of the zones beyond the network.  The crossing of a person for an outside zone
    minimises free-flow time anchor -> crossing -> anchor on the network plus twice the time beyond it (1.3 x straight-line
    distance at the free speed of the crossing's road); anchor = the person's home zone when it is in the BMR, else the first BMR
    zone of the day (through persons: the BMR zone next to the middle of the straight line).  Nothing is taken from counts.
    Capacity: persons are assigned in a random order (--seed) and a crossing takes car trips in an hour and direction only up to
    --attach-max-load (0.8) of its capacity at the sample (trips ending outside: the flow capacity of the link; trips starting
    outside enter at its end node: also the capacity of the links leaving that node, a ramp where a divided road is cut); a person
    whose best crossing is full takes the next best, so the attachment cannot load a road beyond what it carries.
  The hourly car trips of each crossing are printed against its capacity.
Prints the cut statistics (tours by flow, persons kept, legs, attribute coverage, POI placement levels)."""
import os as _os, sys as _sys  # MILES: configured locations (miles.toml)
_sys.path.insert(0, _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')))
from miles_env import MILES_HOME, WORKSPACE, ESTIMATION_RESULTS, ABIT_HOME, MATSIM_HOME, VAE_HOME, PRICING_HOME, PROJECT_ROOT  # noqa: E402,F401
import argparse, csv, gzip, math, collections, sys, os, pickle, random
import numpy as np
ROOT = f"{PROJECT_ROOT}"
ABIT = f"{ABIT_HOME}"; MAT = f"{MATSIM_HOME}"
sys.path.insert(0, f"{MILES_HOME}/activity/lib"); from representative_day import single_day_legs, hhmmss   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--activities", required=True); ap.add_argument("--legs", required=True)
ap.add_argument("--pp", required=True); ap.add_argument("--hh", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--expansion", type=float, default=10.0, help="1/sample fraction of the DAYMAP run (gateway budgets are in persons)")
ap.add_argument("--wfh-pct", type=int, default=0, help="share of employed persons whose work chains are removed (0 = attendance handled by DAYMAP)")
ap.add_argument("--seed", type=int, default=20260707)
ap.add_argument("--pt-submodes", action="store_true", help="2026-11-17: transit legs as DAYMAP chose them, mode bus (BUS) or train (TRAIN, TRAM_METRO), routed by RunBaltimoreToll -Dpt.submodes=true on the bus-only schedule or the full schedule; default: every transit leg mode pt")
ap.add_argument("--residents-only", action="store_true", help="BMR residents only; no cordon gateways, no inflow persons (validation study 2026-11-02; superseded by --no-gateways)")
ap.add_argument("--no-gateways", action="store_true", help="all chain persons touching the BMR (intra, inflow, outflow); cordon gateways and the count-derived inflow cap off (validation study 2026-11-02)")
ap.add_argument("--poi-decay", action="store_true", help="discretionary activities (shopping, recreation, accompany, other) placed on a POI of their zone with the "
                "estimated piecewise distance utility of DAYMAP's destination model from the previous placed activity, instead of uniformly (2026-11-04)")
ap.add_argument("--cut", choices=["tour", "activity"], default="tour", help="2026-11-26: tour = persons with the main activity of a tour (or the home of such a tour) in the BMR; activity = persons with any activity in the BMR")
ap.add_argument("--through", action="store_true", help="2026-11-26 (with --cut activity): keep persons whose car-driver trip between two zones outside the BMR crosses it on the straight line")
ap.add_argument("--edge-attach", action="store_true", help="2026-11-26 (with --no-gateways): activities outside the BMR on a local street of their zone, or (zone beyond the network) attached to the boundary crossing of a major road on the free-flow path")
ap.add_argument("--network", default=f"{MAT}/transit/pt_berlin/network_2024_ptpseudo.xml.gz", help="MATSim network of the run (for --edge-attach)")
ap.add_argument("--attach-max-load", type=float, default=0.8, help="largest hourly car load of a boundary crossing as a share of its capacity (per direction)")
ap.add_argument("--attach-belt", type=float, default=10000.0, help="road ends within this distance (m) of the zones beyond the network are boundary crossings")
ap.add_argument("--zone-attributes", default=f"{ABIT}/input/maryland/zone_attributes.csv")
ap.add_argument("--zone-system", default=f"{ABIT}/input/mito_los/Zonal/zoneSystem.csv")
ap.add_argument("--bmr", default=f"{ABIT}/input/maryland/BMR.txt")
ap.add_argument("--gateways", default=f"{MAT}/network_validation_2023/calibration/cordon_stations_expanded_anchored.csv")
ap.add_argument("--poi", default=f"{ABIT}/input/maryland/poi_index_26985.pkl")
ap.add_argument("--home-buildings", default=f"{ABIT}/input/maryland/home_osm_buildings_26985.pkl")
ap.add_argument("--home-streets", default=f"{ABIT}/input/maryland/home_resid_index_26985.pkl")
ap.add_argument("--zone-shp", default=f"{ABIT}/input/mito_los/Zonal/SMZ_RMZ_02152011inMSTM_EPSG26918.shp")
a = ap.parse_args()
NOGW = a.residents_only or a.no_gateways   # gateways and the inflow cap off
if a.edge_attach and not NOGW: raise SystemExit("--edge-attach needs --no-gateways")
if a.through and a.cut != "activity": raise SystemExit("--through needs --cut activity")
if a.edge_attach and not os.path.exists(a.network): raise SystemExit(f"missing input: {a.network}")
for f in [a.activities, a.legs, a.pp, a.hh, a.zone_attributes, a.zone_system, a.bmr, a.gateways, a.poi, a.home_buildings, a.home_streets, a.zone_shp]:
    if not os.path.exists(f): raise SystemExit(f"missing input: {f}")

BMR = set(int(z) for z in open(a.bmr) if z.strip().isdigit())
zcent = {int(r["id"]): (float(r["x"]), float(r["y"])) for r in csv.DictReader(open(a.zone_attributes))}
zcounty = {int(r["Zone"]): r["COUNTYFIPS"] for r in csv.DictReader(open(a.zone_system))}
def rows(path):
    """dict rows of a CSV or of a parquet file (the final DAYMAP runs keep legs/activities as parquet with text columns)."""
    if str(path).endswith(".parquet"):
        import pyarrow.parquet as pq
        for b in pq.ParquetFile(path).iter_batches(batch_size=200000):
            yield from b.to_pylist()
    else: yield from csv.DictReader(open(path))
def zin(z):
    try: return int(z) in BMR
    except (TypeError, ValueError): return False

# ---- pass 1: tour flows per person from the activities (file grouped by person) ----
def person_blocks(path):
    cur = None; buf = []
    for r in rows(path):
        if r["person_id"] != cur:
            if buf: yield cur, buf
            cur = r["person_id"]; buf = []
        buf.append(r)
    if buf: yield cur, buf
person_flow = {}; person_home = {}; tour_flows = collections.Counter(); kept = set(); workzone = {}; n_nonres = 0; n_old_rule = 0; home_all = {}; p_anchor_zone = {}
for pid, acts in person_blocks(a.activities):
    home = next((x["zone"] for x in acts if x["purpose"] == "HOME"), acts[0]["zone"]); hin = zin(home); flows = []
    if a.through: home_all[pid] = home
    for x in acts:
        if x["activity_type"] in ("MANDATORY", "PRIMARY") and x["purpose"] not in ("HOME", "SUBTOUR"):
            din = zin(x["zone"]); flows.append("intra" if hin and din else "outflow" if hin else "inflow" if din else "ee")
        if x["purpose"] == "WORK" and x["activity_type"] == "MANDATORY" and pid not in workzone: workzone[pid] = x["zone"]   # not a WORK stop (second pass, 2026-10-22)
    keep = [f for f in flows if f != "ee"]
    if keep: n_old_rule += 1
    if a.cut == "activity":   # 2026-11-26: any activity of the day in the BMR
        inb = [zin(x["zone"]) for x in acts]
        if not any(inb): continue
        if a.residents_only and not hin: n_nonres += 1; continue
        kept.add(pid); person_home[pid] = home
        for f in keep: tour_flows[f] += 1
        person_flow[pid] = "inflow" if not hin else "intra" if all(inb) else "outflow"
        p_anchor_zone[pid] = int(home) if hin else int(next(x["zone"] for x in acts if zin(x["zone"])))
        continue
    if not keep: continue
    if a.residents_only and not hin: n_nonres += 1; continue   # residents only: home outside the BMR = not a resident
    kept.add(pid); person_home[pid] = home
    for f in keep: tour_flows[f] += 1
    person_flow[pid] = "inflow" if not hin else "intra" if all(f == "intra" for f in keep) else "outflow"
tot = sum(tour_flows.values()) or 1
print("=== BMR subarea cut (tour level) ===")
for f in ["intra", "inflow", "outflow"]: print(f"  {f:8} {tour_flows[f]:>9,}  {100 * tour_flows[f] / tot:5.1f}%")
print(f"  persons touching the BMR: {len(kept):,} (external-external persons dropped)" if a.cut == "tour" else
      f"  persons with an activity in the BMR: {len(kept):,} (rule --cut tour: {n_old_rule:,}; added {len(kept) - n_old_rule:,})")

# ---- 2026-11-26 through persons: no activity in the BMR, a car-driver trip between two outside zones whose straight line crosses it ----
n_through = 0
if a.through:
    import shapely
    from shapely.geometry import shape as _shape
    import geopandas as _gpd
    _zg = _gpd.read_file(a.zone_shp).to_crs(26985); _zg = _zg[_zg["Zone"].astype(int).isin(BMR)]
    BMRPOLY = shapely.union_all(_zg.geometry.values); shapely.prepare(BMRPOLY)
    bz = np.array(sorted(z for z in BMR if z in zcent)); bxy = np.array([zcent[z] for z in bz])
    cand = {}   # pid -> first (start zone, end zone) pairs of Monday car-driver legs with both ends outside the BMR
    for r in rows(a.legs):
        pid = r["person_id"]
        if pid in kept or r["mode"] != "CAR_DRIVER": continue
        try: st, sz, ez = int(r["start_time_min"]), int(r["start_zone"]), int(r["end_zone"])
        except (TypeError, ValueError): continue
        if st >= 1440 or sz == ez or sz in BMR or ez in BMR or sz not in zcent or ez not in zcent: continue
        cand.setdefault(pid, set()).add((sz, ez))
    pairs = sorted(set(p for v in cand.values() for p in v))
    if pairs:
        P0 = np.array([zcent[p[0]] for p in pairs]); P1 = np.array([zcent[p[1]] for p in pairs])
        seg = shapely.linestrings(np.stack([P0, P1], axis=1)); hit = shapely.intersects(BMRPOLY, seg)
        mid = shapely.get_coordinates(shapely.centroid(shapely.intersection(BMRPOLY, seg[hit])))   # middle of the part inside the region
        anc = {}; 
        for p, m in zip([q for q, h in zip(pairs, hit) if h], mid): anc[p] = int(bz[np.argmin(np.hypot(bxy[:, 0] - m[0], bxy[:, 1] - m[1]))])
        for pid, v in cand.items():
            c = sorted(p for p in v if p in anc)
            if not c: continue
            kept.add(pid); person_home[pid] = home_all.get(pid, ""); person_flow[pid] = "through"; p_anchor_zone[pid] = anc[c[0]]; n_through += 1
    print(f"  through persons (no activity in the BMR, a car-driver trip across it): {n_through:,} of {len(cand):,} persons with a car-driver trip between two outside zones")
    home_all.clear()
if a.no_gateways and not a.residents_only: print("  no gateways: all chain persons touching the BMR kept (inflow included); cordon gateways and inflow cap off")
if a.residents_only: print(f"  residents only: {n_nonres:,} non-resident persons (home outside the BMR, travelling into it) dropped; cordon gateways off")

# ---- SILO attributes of the kept persons ----
pp = {}; hhinc_m = collections.Counter()   # household monthly income = sum over all members of int(annual)/12 (DAYMAP)
for r in csv.DictReader(open(a.pp)):
    if r["id"] in kept: pp[r["id"]] = r
    try: hhinc_m[r.get("hhID", r.get("hhid"))] += int(float(r["income"])) // 12
    except (KeyError, TypeError, ValueError): pass
hhkey = "hhID" if pp and "hhID" in next(iter(pp.values())) else "hhid"
hhids = set(v[hhkey] for v in pp.values()); hh = {}
for r in csv.DictReader(open(a.hh)):
    if r["id"] in hhids: hh[r["id"]] = r

# ---- legs of the kept persons ----
MODEMAP = {"CAR_DRIVER": "car", "CAR_PASSENGER": "ride", "BUS": "pt", "TRAIN": "pt", "TRAM_METRO": "pt", "WALK": "walk", "BIKE": "bike"}
if a.pt_submodes: MODEMAP.update({"BUS": "bus", "TRAIN": "train", "TRAM_METRO": "train"})
ACTMAP = {"HOME": "home", "WORK": "work", "EDUCATION": "education", "SHOPPING": "shopping", "OTHER": "other", "RECREATION": "other", "ACCOMPANY": "other", "SUBTOUR": "other"}
legs_by = collections.defaultdict(list)
for r in rows(a.legs):
    if r["person_id"] in kept:
        try: int(r["start_time_min"])
        except ValueError: continue
        legs_by[r["person_id"]].append(r)
for pid in legs_by: legs_by[pid].sort(key=lambda r: int(r["start_time_min"]))

# ---- cordon gateways (count stations on the BMR cordon): capacity weight and resident-share budget in persons ----
FACMULT = {"Interstate/Freeway": 1.0, "Principal Arterial": 0.35, "Minor Arterial": 0.20, "Collector/Local": 0.10}
RESSHARE = {"Interstate/Freeway": 0.55, "Principal Arterial": 0.75, "Minor Arterial": 0.85, "Collector/Local": 0.90}
gwx, gwy, gwcap, gwbud, gwid = [], [], [], [], []
for r in csv.DictReader(open(a.gateways)):
    try:
        fac = r.get("facility", ""); gwx.append(float(r["x"])); gwy.append(float(r["y"])); gwcap.append(float(r["obs_AADT"]) * FACMULT.get(fac, 0.20))
        gwbud.append(RESSHARE.get(fac, 0.85) * float(r["obs_AADT"]) / 2.0 / a.expansion); gwid.append(r.get("LOCATION_ID", ""))
    except (KeyError, ValueError): pass
gwx, gwy, gwcap, gwbud = map(np.array, (gwx, gwy, gwcap, gwbud)); gw_used = np.zeros(len(gwx)); gw_assign = {}
D0, DPATH = 15000.0, 8000.0
p_anchor = {}
for pid in kept:
    if person_flow.get(pid) == "intra": continue
    wz = workzone.get(pid); anc = zcent.get(int(wz)) if wz and str(wz).lstrip("-").isdigit() and zin(int(wz)) else None
    if anc is None:
        for lg in legs_by.get(pid, []):
            ez = lg.get("end_zone")
            if ez and str(ez).lstrip("-").isdigit() and zin(int(ez)): anc = zcent.get(int(ez)); break
    if anc: p_anchor[pid] = anc
def snap_gw(x, y, pid):
    """One gateway per person, chosen on the path external origin -> gateway -> internal anchor, weighted by the crossing's
    external-entry capacity, hard-capped at its resident-share budget; inflow persons with no open crossing are dropped."""
    if pid in gw_assign:
        i = gw_assign[pid]
        return None if i is None else (float(gwx[i]), float(gwy[i]))
    ax, ay = p_anchor.get(pid, (None, None)); d = np.hypot(gwx - x, gwy - y)
    if ax is not None: path = d + np.hypot(gwx - ax, gwy - ay); w = gwcap * np.exp(-(path - path.min()) / DPATH)
    else: w = gwcap * np.exp(-d / D0)
    wh = np.where(gw_used < gwbud, w, 0.0)
    if wh.sum() > 0:
        ps = int(pid) if str(pid).isdigit() else sum(ord(c) for c in str(pid))
        rng = np.random.default_rng((ps * 2654435761 + int(abs(x)) * 100003 + int(abs(y))) % (2 ** 32)); i = int(rng.choice(len(wh), p=wh / wh.sum()))
    elif person_flow.get(pid) == "inflow": gw_assign[pid] = None; return None
    else: i = int(np.argmin(gw_used / np.maximum(gwbud, 1)))
    gw_assign[pid] = i; gw_used[i] += 1; return float(gwx[i]), float(gwy[i])
def coord(x, y, zone, pid):
    z = int(zone) if str(zone).lstrip("-").isdigit() else -1
    if a.edge_attach and z != -1 and not zin(z) and z not in OFFNET:
        return zcent.get(z, (0.0, 0.0))   # replaced by a point on a local street of the zone (poi_coord / home)
    if z != -1 and not zin(z) and not NOGW:
        cx, cy = zcent.get(z, (None, None))
        if cx is None:
            try: cx, cy = float(x), float(y)
            except (TypeError, ValueError): cx, cy = 0.0, 0.0
        g = snap_gw(cx, cy, pid); return g if g is not None else (cx, cy)
    try:
        fx, fy = float(x), float(y)
        if math.isnan(fx) or math.isnan(fy): raise ValueError
        return fx, fy
    except (TypeError, ValueError): return zcent.get(z, (0.0, 0.0))
def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")

# ---- microlocations: POIs for non-home activities, OSM residential buildings for homes ----
from shapely.geometry import Point; from shapely.prepared import prep; import geopandas as gpd; from pyproj import Transformer
zg = gpd.read_file(a.zone_shp); ZPOLY, ZPREP, ZBB = {}, {}, {}
for _, row in zg.iterrows():
    g = row.geometry
    if g is None or g.is_empty: continue
    zid = int(row["Zone"]); ZPOLY[zid] = g; ZPREP[zid] = prep(g); ZBB[zid] = g.bounds
T = Transformer.from_crs(26918, 26985, always_xy=True); random.seed(a.seed)
POI = pickle.load(open(a.poi, "rb")); POI_ANY = {z: np.vstack([x for x in d.values() if len(x)]) for z, d in POI.items() if any(len(x) for x in d.values())}
PURP_CATS = {"WORK": ["work"], "SHOPPING": ["shopping"], "OTHER": ["other"], "RECREATION": ["recreation", "other"], "ACCOMPANY": ["education", "other"], "SUBTOUR": ["other"], "EDUCATION": ["education", "other"], "HOME": []}
poi_level = collections.Counter(); n_decay = collections.Counter()
def rand_in_zone(zone):
    g = ZPOLY.get(zone)
    if g is None: return None
    pg = ZPREP[zone]; x0, y0, x1, y1 = ZBB[zone]
    for _ in range(80):
        px, py = random.uniform(x0, x1), random.uniform(y0, y1)
        if pg.contains(Point(px, py)): return T.transform(px, py)
    return None
# Distance slopes (per km, knots 1, 2, 5, 10, 20, 50 km) of DAYMAP's primary-destination models (Tables est_dc_*); network km = 1.3 x straight line.
# Conditional on the zone DAYMAP chose, a POI k is drawn with probability proportional to exp(f(1.3 d_k)), d_k its distance from the previous
# placed activity: the destination model's own distance utility applied to the POIs (equal size each) inside the chosen zone.  Nothing fitted.
DC_SLOPES = {"OTHER": [-2.0675, -1.0635, -0.3325, -0.1866, -0.0987, -0.0519, 0.0058], "SHOPPING": [-5.0864, -0.7955, -0.5628, -0.1962, -0.1546, -0.0619, 0.0147],
             "RECREATION": [-3.2715, -0.907, -0.4408, -0.1761, -0.1215, -0.0777, 0.0015], "ACCOMPANY": [-0.0462, -0.49, -0.2724, -0.1543, -0.0609, -0.0382, 0.0319]}
DC_KNOTS = np.array([0, 1, 2, 5, 10, 20, 50, 1e9]); NET_FACTOR = 1.3
def dist_utility(km, slopes):
    km = np.asarray(km, float); u = np.zeros_like(km)
    for k, b in enumerate(slopes): u += b * np.clip(km - DC_KNOTS[k], 0, DC_KNOTS[k + 1] - DC_KNOTS[k])
    return u
def poi_coord(x, y, zone, purpose, anchor=None, prev=None):
    pu = (purpose or "").upper()
    if pu == "HOME": return x, y
    try: zid = int(zone)
    except (TypeError, ValueError): poi_level[(pu, "bad_zone")] += 1; return x, y
    if not zin(zid) and a.edge_attach:   # 2026-11-26: outside the BMR
        if zid in OFFNET: poi_level[(pu, "outside_beyond_network")] += 1; return x, y
        p = street_point(zid, random)
        if p is not None: poi_level[(pu, "outside_local_street")] += 1; return p
        poi_level[(pu, "outside_zone_point")] += 1; return x, y
    if not zin(zid): poi_level[(pu, "gateway")] += 1; return x, y
    zd = POI.get(zid, {})
    for cat in PURP_CATS.get(pu, ["other"]):
        arr = zd.get(cat)
        if arr is not None and len(arr):
            if pu == "SUBTOUR" and anchor is not None:
                d = (arr[:, 0] - anchor[0]) ** 2 + (arr[:, 1] - anchor[1]) ** 2; k = min(8, len(arr)); j = int(np.argpartition(d, k - 1)[:k][random.randrange(k)])
            elif a.poi_decay and prev is not None and pu in DC_SLOPES and len(arr) > 1:
                km = NET_FACTOR * np.hypot(arr[:, 0] - prev[0], arr[:, 1] - prev[1]) / 1e3
                u = dist_utility(km, DC_SLOPES[pu]); w = np.exp(u - u.max()); j = int(np.searchsorted(np.cumsum(w), random.random() * w.sum()))
                j = min(j, len(arr) - 1); n_decay[pu] += 1
            else: j = random.randrange(len(arr))
            poi_level[(pu, cat)] += 1; return float(arr[j, 0]), float(arr[j, 1])
    anyp = POI_ANY.get(zid)
    if anyp is not None and len(anyp): j = random.randrange(len(anyp)); poi_level[(pu, "any_poi")] += 1; return float(anyp[j, 0]), float(anyp[j, 1])
    rp = rand_in_zone(zid)
    if rp is not None: poi_level[(pu, "random_in_zone")] += 1; return rp
    poi_level[(pu, "centroid")] += 1; return x, y
HB = pickle.load(open(a.home_buildings, "rb")); HS = pickle.load(open(a.home_streets, "rb"))
def home_xy(hz, hhid):
    try: z = int(hz)
    except (TypeError, ValueError): return None
    if not zin(z) and a.edge_attach and z not in OFFNET:   # 2026-11-26: home outside the BMR in a zone with roads: one street point per household
        try: seed = int(hhid) & 0x7fffffff
        except (TypeError, ValueError): seed = z
        return street_point(z, random.Random(seed * 2654435761 % (2 ** 32)))
    if not zin(z): return None
    arr = HB.get(z)
    if arr is None or len(arr) == 0: arr = HS.get(z)
    if arr is None or len(arr) == 0: return None
    try: seed = int(hhid) & 0x7fffffff
    except (TypeError, ValueError): seed = z
    j = int(np.random.default_rng((seed * 2654435761) % (2 ** 32)).integers(len(arr))); return float(arr[j][0]), float(arr[j][1])


# ---- 2026-11-26 --edge-attach: activities outside the BMR on the road network (see the module text) ----
OFFNET = set(); att_load = collections.Counter(); att_info = {}
def street_point(zone, rng): return None
def attach_link(pid, zone): return None
if a.edge_attach:
    import re, shapely
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    nxy = {}; L = []; cur = None   # car links: [id, from, to, length, free speed, capacity, OSM class]
    for line in gzip.open(a.network, "rt"):
        if "<node " in line:
            m = re.search(r'id="([^"]+)" x="([^"]+)" y="([^"]+)"', line); nxy[m.group(1)] = (float(m.group(2)), float(m.group(3)))
        elif "<link " in line:
            g = lambda k: re.search(k + r'="([^"]*)"', line).group(1)
            cur = [g("id"), g("from"), g("to"), float(g("length")), float(g("freespeed")), float(g("capacity")), ""] if "car" in g("modes").split(",") else None
            if cur: L.append(cur)
        elif cur is not None and "osm:way:highway" in line: cur[6] = re.search(r">([^<]*)<", line).group(1)
        elif "</link>" in line: cur = None
    nix = {n: i for i, n in enumerate(nxy)}; NX = np.array(list(nxy.values())); NN = len(NX)
    lf = np.array([nix[l[1]] for l in L]); lt = np.array([nix[l[2]] for l in L]); llen = np.array([l[3] for l in L]); lfs = np.array([l[4] for l in L])
    lcap = np.array([l[5] for l in L]); ltyp = np.array([l[6] for l in L]); lid = [l[0] for l in L]; ltt = llen / np.maximum(lfs, 0.1)
    # zone of every link (its midpoint; zone shapes are in EPSG:26918), road length and nearest road of every zone
    TI = Transformer.from_crs(26985, 26918, always_xy=True); mid = (NX[lf] + NX[lt]) / 2; mx, my = TI.transform(mid[:, 0], mid[:, 1])
    zids = sorted(ZPOLY); ztree = shapely.STRtree([ZPOLY[z] for z in zids]); ip, iz = ztree.query(shapely.points(mx, my), predicate="within")
    lzone = np.full(len(L), -1); lzone[ip] = np.array(zids)[iz]
    zkm = collections.Counter(); 
    for z, v in zip(lzone[ip], llen[ip]): zkm[int(z)] += v / 1e3
    ltree = shapely.STRtree(shapely.linestrings(np.stack([NX[lf], NX[lt]], axis=1)))
    allz = sorted(set(zcent) | set(zids)); dcen = {}
    zc_ok = [z for z in allz if z in zcent]; _, dd = ltree.query_nearest(shapely.points(np.array([zcent[z] for z in zc_ok])), return_distance=True, all_matches=False)
    # query_nearest returns one row per input point with all_matches=False
    dcen = dict(zip(zc_ok, dd))
    def beyond(z):   # no road of the network in the zone (or an edge zone with a few metres of road and its point far from any road)
        km2 = ZPOLY[z].area / 1e6 if z in ZPOLY else 0.0
        if zkm.get(z, 0.0) <= 0: return dcen.get(z, 1e9) > 1000 or z in ZPOLY
        return km2 > 0 and zkm[z] / km2 < 0.5 and dcen.get(z, 0.0) > 3000
    OFFNET = set(z for z in allz if z not in BMR and beyond(z))
    # local streets of the zones with roads outside the BMR (no motorway, trunk or ramp)
    LOCAL = ~np.isin(ltyp, ["motorway", "trunk", "motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link"])
    zstreets = {}
    for k in np.nonzero((lzone >= 0) & LOCAL)[0]:
        z = int(lzone[k])
        if z not in BMR and z not in OFFNET: zstreets.setdefault(z, []).append(k)
    zstreets = {z: (np.array(v), np.cumsum(llen[v])) for z, v in zstreets.items()}
    def street_point(zone, rng):
        e = zstreets.get(zone)
        if e is None: return None
        k = e[0][min(int(np.searchsorted(e[1], rng.random() * e[1][-1])), len(e[0]) - 1)]; u = rng.random()
        return float(NX[lf[k], 0] + u * (NX[lt[k], 0] - NX[lf[k], 0])), float(NX[lf[k], 1] + u * (NX[lt[k], 1] - NX[lf[k], 1]))
    # boundary crossings: ends of motorway, trunk and primary roads within the belt around the zones beyond the network
    MAJ = np.isin(ltyp, ["motorway", "trunk", "primary"]); nbm = collections.defaultdict(set); nba = collections.defaultdict(set)
    for u, v in zip(lf, lt): nba[u].add(v); nba[v].add(u)
    for u, v in zip(lf[MAJ], lt[MAJ]): nbm[u].add(v); nbm[v].add(u)
    inl = collections.defaultdict(list); outl = collections.defaultdict(list)
    for k in np.nonzero(MAJ)[0]: inl[lt[k]].append(k); outl[lf[k]].append(k)
    ends = []
    for n, sset in nbm.items():
        if len(sset) == 1: ends.append(n)
        elif len(sset) == 2 and len(nba[n]) == 2 and len(inl[n]) == 1 and len(outl[n]) == 1 and lf[inl[n][0]] != lt[outl[n][0]]:
            v1 = NX[n] - NX[lf[inl[n][0]]]; v2 = NX[lt[outl[n][0]]] - NX[n]   # a turn-around node at a cut carriageway pair (e.g. the I-83 border node)
            if float(v1 @ v2) / max(1e-9, float(np.hypot(*v1) * np.hypot(*v2))) < -0.5: ends.append(n)
    ends = np.array(ends); ex, ey = TI.transform(NX[ends, 0], NX[ends, 1])
    UOFF = shapely.union_all([ZPOLY[z] for z in OFFNET if z in ZPOLY]); ends = ends[shapely.distance(shapely.points(ex, ey), UOFF) <= a.attach_belt]
    CL = []   # crossing = (link, node the link is entered at, node trips from outside start at)
    for n in ends:
        k = max(inl[n], key=lambda q: lcap[q]) if inl[n] else max(outl[n], key=lambda q: lcap[q])
        CL.append((k, lf[k], lt[k]))
    Gf = csr_matrix((ltt, (lf, lt)), shape=(NN, NN)); Gr = csr_matrix((ltt, (lt, lf)), shape=(NN, NN))
    ctree_nodes = np.unique(np.r_[lf, lt]); ntree = shapely.STRtree(shapely.points(NX[ctree_nodes]))
    az = sorted(z for z in zcent if z not in OFFNET and (z in BMR or z in zstreets)); apos = {z: i for i, z in enumerate(az)}
    anode = ctree_nodes[ntree.query_nearest(shapely.points(np.array([zcent[z] for z in az])), all_matches=False)[1]]
    ARR = np.full((len(CL), len(az)), np.inf, np.float32); DEP = np.full((len(CL), len(az)), np.inf, np.float32)
    for c, (k, p, q) in enumerate(CL):
        ARR[c] = dijkstra(Gr, directed=True, indices=int(p))[anode] + ltt[k]; DEP[c] = dijkstra(Gf, directed=True, indices=int(q))[anode]
    RT = ARR + DEP; ok = np.isfinite(RT).mean(axis=1) > 0.99   # a crossing must be reachable from and to the anchors
    CL = [c for c, o in zip(CL, ok) if o]; RT = RT[ok]; cq = NX[[c[2] for c in CL]]; cfs = lfs[[c[0] for c in CL]]
    for k, p, q in CL: att_info[lid[k]] = (ltyp[k], lcap[k], max((lcap[j] for j in np.nonzero(lf == q)[0]), default=0.0), float(NX[q, 0]), float(NX[q, 1]))
    _acache = {}
    def ranked(anchor_zone, zone):   # crossings of a zone beyond the network for an anchor zone, best first (the 12 best)
        key = (anchor_zone, zone)
        if key not in _acache:
            x0, y0 = zcent[zone]; con = 1.3 * np.hypot(cq[:, 0] - x0, cq[:, 1] - y0) / cfs
            cost = 2 * con + (RT[:, apos[anchor_zone]] if anchor_zone in apos else 0.0)
            _acache[key] = np.argsort(cost, kind="stable")[:12]
        return _acache[key]
    # capacity-constrained assignment of the persons' outside zones to crossings, persons in a random order
    capto = np.array([lcap[k] for k, p, q in CL]); capfrom = np.array([min(lcap[k], att_info[lid[k]][2] or lcap[k]) for k, p, q in CL])
    lim = {"to": a.attach_max_load * capto / a.expansion, "from": a.attach_max_load * capfrom / a.expansion}
    load = {"to": np.zeros((len(CL), 40)), "from": np.zeros((len(CL), 40))}; person_att = {}; n_div = 0; n_full = 0; n_asg = 0
    order = sorted(kept, key=lambda x: int(x)); random.Random(a.seed + 1).shuffle(order)
    for pid in order:
        _, pls = single_day_legs(legs_by.get(pid, [])); hz_ = person_home.get(pid, "")
        zs = []; use = collections.defaultdict(list); two = []; asg = {}   # zones beyond the network in order; (direction, hour) of their car trips with the other end on the network; car trips between two such zones
        if not pls and str(hz_).isdigit() and int(hz_) in OFFNET: zs.append(int(hz_))
        for lg in pls:
            try: sz, ez = int(lg["start_zone"]), int(lg["end_zone"])
            except (TypeError, ValueError): continue
            so, eo = sz in OFFNET and sz in zcent, ez in OFFNET and ez in zcent; car = lg["mode"] == "CAR_DRIVER"
            if so and sz not in zs: zs.append(sz)
            if eo and ez not in zs: zs.append(ez)
            hs, he = min(39, max(0, lg["_tod_start"]) // 60), min(39, max(0, lg["_tod_end"]) // 60)
            if car and so and not eo: use[sz].append(("from", hs))
            if car and eo and not so: use[ez].append(("to", he))
            if car and so and eo and sz != ez: two.append((sz, ez, hs, he))
        for z in zs:
            rk = ranked(p_anchor_zone.get(pid), z); pick = None
            def uses(c):   # the trips of zone z over crossing c: also those to / from an outside zone already at another crossing
                return use[z] + [("from", hs) for sz, ez, hs, he in two if sz == z and asg.get(ez, c) != c] + [("to", he) for sz, ez, hs, he in two if ez == z and asg.get(sz, c) != c]
            for c in rk:
                if all(load[d][c, h] + 1 <= lim[d][c] for d, h in uses(int(c))): pick = int(c); break
            if pick is None: pick = int(rk[0]); n_full += 1
            elif pick != int(rk[0]): n_div += 1
            for d, h in uses(pick): load[d][pick, h] += 1
            for sz, ez, hs, he in two:   # the other end of these trips, at its own crossing
                if sz == z and asg.get(ez, pick) != pick: load["to"][asg[ez], he] += 1
                if ez == z and asg.get(sz, pick) != pick: load["from"][asg[sz], hs] += 1
            asg[z] = pick; person_att[(pid, z)] = lid[CL[pick][0]]; n_asg += 1
    def attach_link(pid, zone): return person_att.get((pid, zone)) or lid[CL[int(ranked(p_anchor_zone.get(pid), zone)[0])][0]]
    print(f"[edge-attach] person x outside-zone assignments {n_asg:,}: best crossing {n_asg - n_div - n_full:,}, a next-best one because the best was at "
          f"{a.attach_max_load:g} of its hourly capacity {n_div:,}, none of the 12 best with room (best kept) {n_full:,}")
    print(f"[edge-attach] network {os.path.basename(a.network)}: {len(L):,} car links; zones outside the BMR with roads {len(zstreets):,}, beyond the network {len(OFFNET):,}; "
          f"boundary crossings {len(CL)} ({dict(collections.Counter(ltyp[c[0]] for c in CL))}) of {len(ends)} road ends in the belt")
def alink(zone, pid):
    """link attribute of an activity in a zone beyond the network ('' for every other activity)"""
    if not a.edge_attach: return ""
    try: z = int(zone)
    except (TypeError, ValueError): return ""
    if z not in OFFNET or z not in zcent: return ""
    return f' link="{attach_link(pid, z)}"'

# ---- inflow persons whose every reachable crossing is at its budget are dropped (resident-only scope of the cordon counts) ----
dropped_inflow = set()
for pid in sorted(kept, key=lambda x: int(x)):
    if person_flow.get(pid) == "inflow" and not NOGW:
        hz = person_home.get(pid, ""); z = int(hz) if str(hz).lstrip("-").isdigit() else -1; cx, cy = zcent.get(z, (0.0, 0.0))
        if snap_gw(cx, cy, pid) is None: dropped_inflow.add(pid)
print(f"[inflow cap] {len(dropped_inflow):,} inflow persons dropped (their boundary sector is over its cordon budget)")

GENDER = {"1": "MALE", "2": "FEMALE"}; OCC = {"0": "TODDLER", "1": "EMPLOYED", "2": "UNEMPLOYED", "3": "STUDENT", "4": "RETIREE"}
FIELDS = ["age", "gender", "occupation", "driversLicense", "hhSize", "autos", "hhIncome", "personIncome", "race", "homeZone", "homeCounty", "workZone", "flow"]
n_same_crossing = 0
cov = collections.Counter(); ntot = 0; cross = 0; nlegs = 0; wfh_persons = 0; legs_by_mode = collections.Counter()
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
out = gzip.open(a.out, "wt", encoding="utf-8")
out.write('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE population SYSTEM "http://www.matsim.org/files/dtd/population_v6.dtd">\n<population>\n')
for pid in sorted(kept, key=lambda x: int(x)):
    if pid in dropped_inflow: continue
    p = pp.get(pid)
    if p is None: continue
    h = hh.get(p[hhkey], {}); hz = person_home.get(pid, ""); hxy = home_xy(hz, p.get(hhkey, ""))
    attrs = {"age": p.get("age"), "gender": GENDER.get(p.get("gender"), ""), "occupation": OCC.get(p.get("occupation"), ""), "driversLicense": p.get("driversLicense"),
             "hhSize": h.get("hhSize"), "autos": h.get("autos"), "hhIncome": h.get("income") or 12 * hhinc_m.get(p[hhkey], 0), "personIncome": p.get("income"), "race": (p.get("race") or "").strip('"'),
             "homeZone": hz, "homeCounty": zcounty.get(int(hz)) if str(hz).isdigit() else "", "workZone": workzone.get(pid, ""), "flow": person_flow.get(pid, "")}
    ntot += 1
    for f in FIELDS:
        if attrs.get(f) not in (None, "", "None"): cov[f] += 1
    out.write(f'  <person id="{esc(pid)}">\n    <attributes>\n')
    for f in FIELDS:
        v = attrs.get(f)
        if v in (None, "", "None"): continue
        cls = "java.lang.Integer" if f in ("age", "hhSize", "autos", "hhIncome", "personIncome", "homeZone", "workZone") and str(v).lstrip("-").isdigit() else "java.lang.String"
        out.write(f'      <attribute name="{f}" class="{cls}">{esc(v)}</attribute>\n')
    out.write('    </attributes>\n    <plan selected="yes">\n')
    best, ls = single_day_legs(legs_by.get(pid, []))
    if ls and a.wfh_pct > 0 and p.get("occupation") == "1" and (int(pid) * 2654435761) % 100 < a.wfh_pct:
        chains, cur = [], []
        for lg in ls:
            cur.append(lg)
            if str(lg["next_purpose"]).upper() == "HOME": chains.append(cur); cur = []
        if cur: chains.append(cur)
        nls = [l for c in chains if not any(str(l["next_purpose"]).upper() == "WORK" or str(l["previous_purpose"]).upper() == "WORK" for l in c) for l in c]
        if len(nls) < len(ls): wfh_persons += 1; ls = nls
    if not ls:
        x, y = hxy if hxy else (zcent.get(int(hz), (0.0, 0.0)) if a.edge_attach and str(hz).isdigit() else coord(0, 0, hz, pid))
        out.write(f'      <activity type="home"{"" if hxy else alink(hz, pid)} x="{x:.2f}" y="{y:.2f}"/>\n')
    else:
        f0 = ls[0]; x, y = coord(f0["start_x"], f0["start_y"], f0["start_zone"], pid); clock = max(0, f0["_tod_start"]); rp0 = f0["previous_purpose"]; at0 = ACTMAP.get(rp0, "other")
        if str(rp0).upper() == "HOME" and hxy: x, y = hxy
        else: x, y = poi_coord(x, y, f0["start_zone"], rp0, anchor=(x, y))
        lk0 = "" if (str(rp0).upper() == "HOME" and hxy) else alink(f0["start_zone"], pid); plk = lk0
        out.write(f'      <activity type="{at0}"{lk0} x="{x:.2f}" y="{y:.2f}" end_time="{hhmmss(clock)}"/>\n')
        for i, leg in enumerate(ls):
            mode = MODEMAP.get(leg["mode"], "walk"); legs_by_mode[mode] += 1; nlegs += 1
            out.write(f'      <leg mode="{mode}"/>\n')
            lk = "" if (str(leg["next_purpose"]).upper() == "HOME" and hxy) else alink(leg["end_zone"], pid)
            if mode == "car" and lk != plk:   # a car trip over a boundary crossing (a trip between two activities at the same crossing uses no road)
                if plk: att_load[(plk[7:-1], "from", clock // 60)] += 1
                if lk: att_load[(lk[7:-1], "to", max(clock, leg["_tod_end"]) // 60)] += 1
            if mode == "car" and lk and lk == plk: n_same_crossing += 1
            plk = lk
            nx, ny = coord(leg["end_x"], leg["end_y"], leg["end_zone"], pid); rp = leg["next_purpose"]; at = ACTMAP.get(rp, "other")
            if str(rp).upper() == "HOME" and hxy: nx, ny = hxy
            else: nx, ny = poi_coord(nx, ny, leg["end_zone"], rp, anchor=(nx, ny), prev=(x, y))
            if i < len(ls) - 1:
                dep = ls[i + 1]["_tod_start"]
                if dep <= clock: cross += 1
                dep = max(dep, clock + 1); clock = dep
                out.write(f'      <activity type="{at}"{lk} x="{nx:.2f}" y="{ny:.2f}" end_time="{hhmmss(dep)}"/>\n'); x, y = nx, ny
            else: out.write(f'      <activity type="{at}"{lk} x="{nx:.2f}" y="{ny:.2f}"/>\n')
    out.write('    </plan>\n  </person>\n')
out.write('</population>\n'); out.close()
print(f"\nMATSim population: {ntot:,} persons, {nlegs:,} legs (one weekday each) -> {a.out}")
print(f"legs by mode: {dict(sorted(legs_by_mode.items()))}; same-minute departures made monotonic: {cross}; WFH chains removed: {wfh_persons:,}")
print("person flow:", dict(collections.Counter(person_flow[p] for p in kept if p not in dropped_inflow and p in pp)))
over = [(gwid[i], gw_used[i], gwbud[i]) for i in range(len(gwid)) if gw_used[i] > gwbud[i] * 1.05]
print(f"[gateway] persons assigned {int(gw_used.sum()):,}; budget {int(gwbud.sum()):,}; over-budget crossings {len(over)}")
print("attribute coverage: " + ", ".join(f"{f} {100 * cov[f] / max(1, ntot):.0f}%" for f in FIELDS))
onpoi = sum(v for k, v in poi_level.items() if k[1] in ("work", "shopping", "other", "recreation", "education", "any_poi")); nonhome = sum(poi_level.values())
print(f"POI placement: {onpoi:,} of {nonhome:,} non-home activities on a real POI ({100 * onpoi / max(1, nonhome):.1f}%); levels: {dict(sorted(poi_level.items()))}")
print("distance-aware POI placement (--poi-decay):", dict(n_decay))
if a.edge_attach:
    # car trips at each boundary crossing against its capacity at the sample: trips ending there pass the link, trips starting there
    # enter at its end node and leave on the links from that node
    tot = collections.Counter(); peak = {}
    for (lk, d, h), v in att_load.items():
        tot[lk] += v; cap = att_info[lk][1] if d == "to" else min(att_info[lk][1], att_info[lk][2] or att_info[lk][1])
        r = v / max(1e-9, cap / a.expansion)
        if r > peak.get(lk, (0,))[0]: peak[lk] = (r, d, h, v, cap)
    print(f"[edge-attach] car trip ends at boundary crossings: {sum(tot.values()):,} at {len(tot)} crossings (sample; x {a.expansion:g} = per day); "
          f"car trips between two activities at the same crossing (both beyond the network, no road used): {n_same_crossing:,}")
    print("[edge-attach] crossings by largest hourly load / capacity (capacity veh/h of the full network; load = sample trips in the hour x expansion):")
    for lk, (r, d, h, v, cap) in sorted(peak.items(), key=lambda kv: -kv[1][0])[:12]:
        print(f"    link {lk:>12} {att_info[lk][0]:9s} x {att_info[lk][3]:.0f} y {att_info[lk][4]:.0f}: day {tot[lk] * a.expansion:9,.0f}; peak {v * a.expansion:7,.0f} veh/h {d} outside at {h}h, capacity {cap:6,.0f}, ratio {r:.2f}")
    over = [lk for lk, p in peak.items() if p[0] > 0.9]
    print(f"[edge-attach] crossings with a peak hourly load above 0.9 of capacity: {len(over)}" + (f" {over}" if over else ""))
