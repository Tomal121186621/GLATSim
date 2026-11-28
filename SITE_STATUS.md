# MILES site: status of every page (2026-11-28)

Working copy only: nothing was deployed or pushed. The published site (branch `gh-pages`) is still the version of
about 2026-11-21/23. This file is not part of the built site.

Status words: **current** = agrees with the model as it stands; **revised** = rewritten now for the stable parts;
**held** = results or estimates removed, structure kept, to be filled after the final three-seed run;
**removed** = page deleted from `docs/` (content stays in git history).

## Pages

| Page | Status | What changed / what is pending |
|---|---|---|
| `index.md` + `overrides/home.html` | revised | 12.6 M persons (current 2016 base); links to the count map removed; validation button now leads to the test design. Background video is from an earlier run (see questions). |
| `overrides/main.html` (announcement bar) | revised | No longer advertises the result tables of "28 models" and the count map. |
| `get-started/index.md` | current | |
| `get-started/installation.md` | revised | Folder `activity/engine/DAYMAP`; memory requirement. |
| `get-started/repository.md` | revised | Renamed folders; `adopted_settings.sh`; `estimation/website`. |
| `get-started/running.md` | revised | Final-run sequence: three chains, adopted land-use settings, DAYMAP with the work-at-home file and seed, converter options (`--pt-submodes --no-gateways --cut activity --through --edge-attach`), MATSim transit switches, link hours. School step removed (schools run inside SILO). `miles chain daymap`. |
| `get-started/runtime.md` | revised | Run times of the current set-up; the table "scale of a 2024 run" (counts of an interim run) removed. |
| `model-design/index.md` | revised | Imposed / calibrated lists (age structure, housing costs, death rates, work-at-home shares; car constants). |
| `model-design/population.md` | revised | Counts of the current 2016 base read from the base files; car assignment of the base; a correlation of an earlier base removed. |
| `model-design/landuse.md` | revised | Income floor $10,000 and the 30 % cost-burden break written out; car ownership in two stages (ACS, survey licence terms, constants shifted to ACS shares); workplace income groups and choice set; table of demographic events and rules (life table, leaving home, in-migrants, housing costs, permits, age control, licences, enrolment). Before/after narrative removed. |
| `model-design/schools.md` | revised | Seats (hard K-12 limit, college not a limit), income groups, school inventory vintage, college sample without dormitory students. |
| `model-design/activity.md` | revised | Rules of the generation (attendance by licence and county work-at-home share, cars of '3 or more' households, one start draw, travel times before and after the mode is known, short work episodes, trips after midnight); stop-model logsum; mode section reduced to structure. |
| `model-design/assignment.md` | revised | Demand as rules, not counts (who is included, crossing persons, boundary attachment); transit router settings (1,600 m, waiting and walking weights, capacity routing, bus/train kept, capacity allowance). |
| `model-design/transit.md` | revised | Same transit settings; two literature sources added (please verify the citations). |
| `inputs-outputs/index.md`, `zones-networks.md`, `outputs.md` | current | |
| `inputs-outputs/inputs.md` (data page) | revised | New inputs: survey for licence terms, ACS housing costs, life table 2017, age structure, permits outside Maryland, work-at-home shares 2024, ACS PUMS 2020-24 for cars of 3+. |
| `inputs-outputs/configuration.md` | revised | Keys of the adopted settings; calibrated values removed (recalibration running); DAYMAP and transit switches. |
| `inputs-outputs/data/*.md` (11 pages) | current | Descriptions of observed data; not touched. Several data dictionaries have 7-11 columns (as before). |
| `applying/index.md`, `applying/scenarios.md` | current | Scenarios page still recommends "at least five seeds". |
| `applying/i695.md` | current, flagged | Already marked as an earlier version of the chain; its qualitative findings are from that version (see questions). |
| `calibration-validation/index.md` | revised | Headline results removed; status paragraph; map card removed. |
| `calibration-validation/estimation.md` | revised | Overview table generated; mode rows without numbers. |
| `calibration-validation/estimates/index.md` | revised | |
| `calibration-validation/estimates/landuse.md` | revised | Residential PUMA and dwelling (floor $10,000), car ownership (two stages) generated from the estimate files; workplace table kept (estimates unchanged), income-group labels corrected to the survey classes ($35k / $75k / $150k). |
| `calibration-validation/estimates/schools.md` | current | Estimates unchanged since 11-18; income-group labels corrected. |
| `calibration-validation/estimates/locations.md` | revised | All ten tables generated; stop models are the re-estimates of 11-28; main destination and work business (usual workplace) were also behind. Hold-out maps of re-estimated models removed. |
| `calibration-validation/estimates/tour-formation.md` | revised | Tables generated; outing generation was behind (7 parameters). |
| `calibration-validation/estimates/modes.md` | held | Structure only (segments, alternatives, bus/train rule); all estimates removed. |
| `calibration-validation/calibration.md` | revised, values held | Adjusters and their measures, leave-home target as base share plus observed change, car constants. No adjuster values. |
| `calibration-validation/validation/index.md` | held | Design, data and measures; no results. Three chains instead of five seeds / ten replications. |
| `calibration-validation/validation/population.md` | held | What is compared; figures and numbers removed (base population rebuilt after they were drawn: 4.76 M households now; cars re-assigned 11-22). Does not need the final run, only a redraw on the current base. |
| `calibration-validation/validation/landuse.md`, `schools.md`, `activities.md`, `traffic.md` | held | What is compared with what; no results. |
| `calibration-validation/validation/county.md` | held | Same. |
| `calibration-validation/validation/interstates.md` | removed | Station tables of an interim run. |
| `calibration-validation/validation/map.md` + `assets/maps/validation_map.html` | removed | Count map of an interim run. |
| `calibration-validation/baselines.md` | current, flagged | Announces comparisons with the original SILO and activity models (see questions). |
| `calibration-validation/limitations.md` | revised | Plain list: no trucks / through traffic; college sample without dormitory students; workplace choice set limited to zones with vacancies in application; school inventory vintage; transit ridership after 2020 against a 2017/18 survey; school seats; work-at-home as input; cars above three; race; tenure. Items with interim numbers removed. |
| `developers/index.md` | current | |
| `developers/population.md` | revised | Folder and script names of the repository (`population/base_year`). |
| `developers/silo.md` | revised | Classes of the current engine; coefficient sources. |
| `developers/activity.md` | revised | Switches of the final runs; note that engine source and parameter set follow with the final runs. |
| `developers/matsim.md`, `pipeline.md`, `estimation-package.md` | revised | Transit classes and properties; converter options; `DAYMAP/` folder; table generator. |
| `about/*` (5 pages) | current | |

## Names

- Repository folders renamed: `activity/engine/ABIT` -> `activity/engine/DAYMAP`, `estimation/package/ABIT` ->
  `estimation/package/DAYMAP` (tools and `miles estimate` adjusted). Figure files `fig_mast_*` renamed `fig_daymap_*`
  or removed. `miles chain daymap` (the old stage name still works).
- Still on the site, because they are identifiers of the code: class `abm.RunAbitMarylandLos`, `-Dabit.seed`,
  `ABIT_ATTENDANCE_FILE`, `paths.abit_home`, property `car.ownership.respec.location.file`. "ABIT" otherwise only as
  credit for the code base.
- Not on the site: MAST, TERP, MILES-Day, run names, coefficient-set names, old workspace folder names.

## Code copy in the repository

Synced now (stable parts):

- `estimation/package/{SILO,DAYMAP}/<model>/model/` of the land-use models and DAYMAP models 01-13 (scripts, published
  estimates, READMEs); new folder `SILO/04_car_ownership_rts` (script and its four result tables).
- `estimation/website/build_estimate_pages.py` (rewritten) and `estimation/website/estimation_fit.csv`.
- `landuse/engine/src` (31 Java files) and `landuse/engine/silo_changes.patch` from the current engine checkout;
  `landuse/engine_inputs`: residential coefficients (floor 10,000), car-ownership licence coefficients and constants,
  PUMA attributes for every zone, leave-home table, housing-cost index, life table 2017, age control, permits,
  education transitions, zone attributes; `landuse/run/adopted_settings.sh`; `landuse/README.md`.
- `assignment/engine/matsim-run` (runner with capacity routing, waiting and walking weights), `assignment/transit/vehicle_types.py`.
- `pipeline/run_chain.py` (transit switches, `daymap` stage name), `pipeline/activities_to_matsim.py` and
  `activity/lib/representative_day.py` (current converter), `miles_cli.py` (plans options, three seeds).

Out of date and left:

- `activity/engine/DAYMAP` (Java) and `activity/parameters` (coefficient set, `run_params.csv`, `tasha_params.csv`,
  `cars_3plus_by_persons16.csv`, `dest_choice_mnl.csv`): wait for the tour mode re-estimation, then sync together.
- `estimation/package/DAYMAP/14-20` (mode models), every `input/code`, notebook, `RUN.json` and `INSTRUCTIONS.pdf` of the package.
- `landuse/calibration` (earlier procedure and values), `landuse/run/run_seeds.py` / `write_properties.py`,
  `landuse/inputs` builders (life table, price index, leave-home table, age control, permits outside Maryland, car constants),
  `landuse/coefficients/write_*.py`, `landuse/validation`.
- `pipeline/run_chain.py` beyond the switches above (workspace layout `2_silo`, `3_abit`, `4_matsim`), `assignment/run_seeds.sh`,
  `activity/run_*.py`, `reports/` validation scripts, `miles.example.toml` defaults.
- The working tree holds about 270 files with uncommitted mechanical path rewrites from the folder renames of 11-23
  (not committed here), and two untracked backup files `docs/model-design/landuse.md_pre1122x`,
  `landuse/README.md_pre1122x` (excluded from the site build by `exclude_docs`).

## Figures to regenerate

After the final run: every figure of land use, schools, activities, traffic, county view, interstates; the count map;
the home-page traffic video.
Without the final run (current base population / current estimates): population validation figures (stage 1, pairs,
PUMA, county heat map and bars); hold-out maps of residential location, main destination, the four stop models and
work business (usual workplace).

## How to rebuild

    python estimation/website/build_estimate_pages.py [--sync <project folder>]
    ~/.venvs/docs/bin/mkdocs build --strict
