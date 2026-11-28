# Model 11: Outings from the usual workplace: generation (binary logit)

y = 1 if the worker made at least one outing during the (merged) work episode at the usual workplace. Constant, work duration 0-4 h and 4-7 h (per h; above 7 h has slope 0, not in the model), arrival before 7:00 / from 10:00 (reference 7-10), workplace zone with at least 10,000 jobs per km2, ln(1 + home-workplace km).

Reference: est_subtour.tex, first table (tab:est_subtour_gen). `reference_estimates.csv`: coefficients and robust s.e. at full precision (project output), the article values, LL(0), LL, N, K.

Run (Biogeme 3.3.5 venv):

    ~/.venvs/biogeme/bin/python estimate_outing_generation.py --evaluate            # LL at the reference estimates (writes nothing)
    ~/.venvs/biogeme/bin/python estimate_outing_generation.py                       # estimation; results in ../output
    ~/.venvs/biogeme/bin/python compare_with_reference.py            # ../output/comparison.csv

Options: `--half holdout` evaluates the hold-out half; `--at full` uses the full-precision estimates instead of the article's rounded ones; `--outdir DIR` puts the Biogeme files elsewhere.

Special handling: none (unweighted, all alternatives in one formula, robust s.e. = Biogeme's sandwich).

The secondary work episode term is left out: it rested on 2 outings among 339 such episodes. These episodes start from 15:00, so they carry the arrival-from-10:00 term.

Verification (2026-11-22):

| | Biogeme | reference |
|---|---|---|
| LL at the article estimates, estimation half (N 8,613, K 7) | -3069.0965 | -3069.1 (article) |
| LL at the full-precision estimates | -3069.0965 | -3069.0965 (project) |
| LL hold-out half, article estimates | -3090.4249 | -3090.4 (article) |

Biogeme estimation run on 2026-11-22 (output in `../output`): LL -3069.0965; these are the reference estimates.
