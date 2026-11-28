# 04 Stop location: accompanying stops

Article table: est_stop_ACCOMPANY_stop (Stop location, accompanying). N 3,515, K 21.

## Model
Multinomial logit over all 1,588 zones (no sampling of alternatives) with sequential anchors: a = the location the person comes from, b = the next anchor of the tour (primary destination or home).

V_j = B_ln_school_enrolment ln(1 + school enrolment_j) + detour pieces + mode-choice logsum of the detour + stop in the zone of a / of b + area dummies + ln(zone area, km²) + land-use mix + outside the counties (states) of both anchors + ln(1 + detour) × person / tour flags

- detour t = max(0, d(a,j) + d(j,b) - d(a,b)), car distance of the 2016 skim (km, intrazonal 0.5 √area); pieces clip(t - lo, 0, hi - lo). Pieces 1-2, 2-5, 5-10, 10-20 and above 20 km; the 0-1 km piece is held at 0, as in models 02, 03, 05 and 08, because estimated freely it was positive.
- Area dummies: Baltimore City, Washington DC, high job-density zone (at least 10,000 jobs per km²), Virginia, Delaware / Pennsylvania / West Virginia. The parameter `B_central_business_district` is the high job-density zone flag (zone column `cbd`).
- Attraction: one variable, school enrolment, entered as B_ln_school_enrolment ln(1 + school enrolment_j). Zone area: area_j in km², at least 0.05 km². No bounds.
- Location mixture (survey traffic zones spread over model zones): up to 4 anchor configurations c (zones of a and b, weight w_c) and up to 4 possible zones z_k of the stop (weight b_k):
  L_n = Σ_c w_c Σ_k b_k exp(V_c,z_k) / Σ_j exp(V_c,j), LL = Σ_n ln L_n. Exactly the likelihood of the estimation; no sampling, no approximation.
- Unweighted, robust (sandwich) standard errors.

## Mode-choice logsum (input from other models)
The variable `ls` = LS(a,j) + LS(j,b) - LS(a,b), LS = logsum of the adopted tour mode model of the other segment (recreation / accompanying flag set) for a round trip between the two zones, with the person of the record, stops = 1, joint = 0, both periods = the period of the start of the tour's main activity. It is computed as the engine computes its variable `lstour` (`input/code/mode_logsum_new.py`, written term by term from `MarylandTourNestedModeChoice.logsum`; numerical check and remaining differences in `00_shared_data/mode_choice_logsums/README.md`): coefficients `00_shared_data/mode_choice_logsums/tour_mode_choice.csv` (copy of the adopted `DAYMAP/input/coefficients/tour_mode_choice.csv`), bus / train only with a routed path (no regional prior), car driver available to licensed persons of 16 and more with or without a household car; level of service `00_shared_data/skims/mode_choice_periods`, `mode_choice_inputs/parking_paid_share.csv`. The values are stored in the Biogeme data (`ls_<c>_<j>`). When the adopted tour mode coefficients change: `python3 DAYMAP/estimation/00_shared_data/mode_choice_logsums/rebuild_stop_logsums.py --adopt`.

## Run (Biogeme 3.3.5 venv)
```
cd model
~/.venvs/biogeme/bin/python estimate_stop_accompanying.py --evaluate --at article   # LL at the article estimates, writes nothing
~/.venvs/biogeme/bin/python estimate_stop_accompanying.py                           # estimation -> ../output (see memory below)
~/.venvs/biogeme/bin/python compare_with_reference.py                       # estimates vs reference_estimates.csv
```
Options: `--half holdout`, `--at full` (full-precision estimates), `--outdir DIR`.
The data in `../input/data` is ready (237 MB estimation, 235 MB hold-out, float32 parquet in parts of 1,000 records); `../input/code` rebuilds it (project Python with torch).

## Files
- `reference_estimates.csv`: article coefficients and robust s.e. (rounded), the project output at full precision, p-values, LL(0), LL, N, K.
- `compare_with_reference.py`: compares a run in `../output` with it.

## Verification (estimation half, all 3,515 records)
| | LL |
|---|---|
| Estimates of 2026-11-28 (rebuilt logsum), Newton's method, full precision | -12,494.7164 |
| the same, hold-out half (3,554 records) | -12,057.2598 |
| Estimates of before (logsum of the 2026-11-09 tour mode coefficients, with the regional transit prior) | -12,496.6846 |
| Biogeme evaluation at the new estimates | not run |

The estimates were found by Newton's method with the analytic score and Hessian of this script's utility (`../../tools/newton_location.py`; same likelihood as Biogeme). Before the rebuild the same code reproduced the earlier estimates on the earlier data (largest gradient below 0.01 at the reference; from a start at 0.6 times the reference the shopping model returned to it within 1e-5). `reference_estimates.csv` holds the new estimates; its `article_*` columns are their rounded values, the article table itself has not been regenerated.

The hold-out half was also used in the specification search, so its log-likelihood is not a fully independent test.

## Estimation memory
Measured (shopping stops, Biogeme 3.3.5 default JIT): compiling and evaluating the log-likelihood, its gradient and the BHHH matrix on 20 records with ONE anchor configuration took 29 min and 6.1 GB peak memory (compile dominated; the machine was under memory pressure). The estimation expression has up to 4 configurations (4 x 1,588 utilities plus the candidate zones, about 4 times larger), so compiling alone is expected to need about 25 GB or more and several hours, and the reverse-mode intermediates at run time about (expression nodes x records x 8 bytes), i.e. roughly 10-30 GB more (4,000-8,000 records); with the default analytical Hessian more again. Expected total: about 30-50 GB. This does not fit on this machine (48 GB, about 45 GB used by other jobs): the exact full-set mixture estimation in Biogeme is infeasible here and was not run. It needs a machine with about 64 GB free; in biogeme.toml set calculating_second_derivatives = "never" (BHHH) or analytical_hessian_mode = "chunked" to limit the Hessian. The likelihood is not changed or approximated. The evaluation at given coefficients (--evaluate, use_jit=False) needs under 2 GB.
