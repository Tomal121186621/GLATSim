# Run the chain

Every step is one `glatsim` command or one script of the repository. Add `--dry-run` to a `glatsim` command to see what
it would run.

```mermaid
flowchart LR
  s1[1 Population] --> s2[2 Coefficients] --> s3[3 Calibrate] --> s4[4 Land use and schools] --> s5[5 Activities] --> s6[6 Plans] --> s7[7 Traffic]
```

The final runs are three independent chains: seed *k* = 1, 2, 3 is used for land use, activities and traffic of
chain *k*.

## 1. Synthetic population (2016)

```bash
glatsim population all            # preprocess, targets, train, generate, workplaces, export, validate
glatsim population base-year      # fit to ACS controls, place in zones, external workplaces, export for SILO
glatsim population validate
```

Train or generate on their own: `glatsim population train --tag full`, `glatsim population generate --tag full`.

**Output:** `hh_2016.csv`, `pp_2016.csv`, `dd_2016.csv`, `jj_2016.csv`.

## 2. Coefficients into the engines

The adopted coefficient files of the land-use models are in `landuse/engine_inputs/`, those of TOMO in
`activity/parameters/`.

```bash
glatsim sync                      # copy landuse/engine_inputs into the workspace
glatsim landuse base-workplaces   # 2016 workplaces with the estimated workplace model
glatsim landuse check             # engine utilities against the estimates
```

To rebuild the coefficient files from your own estimation results: `glatsim landuse coefficients`,
`glatsim activity parameters`, `glatsim activity distributions`.

## 3. Calibrate the land-use model (2016–2020)

```bash
glatsim landuse calibrate --rounds 6
```

The calibrated adjusters are written to `landuse/calibration/calibrated_parameters.json`.

## 4. Land use and school location, 2016–2024

`landuse/run/adopted_settings.sh` holds the switches of the final runs (residential location with its income floor,
car ownership with licence terms, school seats, licences, demography, housing costs, population control). School
location runs inside SILO every simulated year.

```bash
source landuse/run/adopted_settings.sh
OOS_SET="$ADOPTED_SET" glatsim landuse seeds --seeds 3 --parallel 1   # seeds 1-3, one at a time, 2016-2024
glatsim landuse validate <scenario>                                   # year by year against observed data
```

## 5. Activities (TOMO, 2024)

One run per chain on 10 % of the households, with the chain's seed. The work-at-home shares of the simulated year are
passed as a file with the columns `countyfips,p`.

```bash
ABIT_ATTENDANCE_FILE=work_at_home_2024.csv JAVA_TOOL_OPTIONS="-Dabit.seed=1" \
  python pipeline/run_chain.py --threads 12 --xmx 32g --sample 0.1 daymap 2024 --silo-scen <scenario> --skims base
```

The run reads its own copy of the coefficient set, written into the run folder. Two runs with the same inputs and
seed give the same plans. (`abit.seed` and the `ABIT_` variables keep the names of the code base TOMO is built on.)

## 6. MATSim plans

```bash
python pipeline/activities_to_matsim.py --activities activities.csv --legs legs.csv --pp pp_2024.csv --hh hh_2024.csv \
       --out population_2024_raw.xml.gz --pt-submodes --no-gateways --cut activity --through --edge-attach
python pipeline/snap_to_network.py network_2024.xml.gz population_2024_raw.xml.gz population_2024.xml.gz
```

`glatsim assignment plans --activities … --legs … --pp … --hh … --out population_2024.xml.gz` runs both.

| Option | Meaning |
|---|---|
| `--pt-submodes` | transit legs keep the bus or train choice of TOMO |
| `--no-gateways` | no synthetic or count-based traffic at the boundary; every model person with a tour in the study area is kept |
| `--cut activity` | a person is kept when any activity of the day is in the study area |
| `--through` | persons whose car trip between two zones outside crosses the study area are kept |
| `--edge-attach` | activities outside the study area go to a street of their zone or, beyond the network, to the boundary crossing of a major road |

## 7. Traffic assignment (MATSim, 2024)

```bash
MATSIM_PT=berlin MATSIM_PT_LIT=1 MATSIM_PT_SUB=1 MATSIM_PT_CAP=1 MATSIM_PT_WW=1 MATSIM_PT_RADIUS=1600 MATSIM_PT_CAPNOISE=0.975 \
  python pipeline/run_chain.py --threads 12 --xmx 32g matsim 2024 2024 1 --iterations 100 --sample 0.1 \
         --toll assignment/network/roadpricing_HARB_2024.xml --plans population_2024.xml.gz
python assignment/validation/extract_link_hours.py output_events.xml.gz output_transitVehicles.xml.gz link_hours_s1.csv.gz
glatsim assignment validate
```

| Switch | Meaning |
|---|---|
| `MATSIM_PT=berlin` | transit vehicles on their own links and on schedule; stuck vehicles kept; boarding by alighting stop; car access to rail stations |
| `MATSIM_PT_LIT=1` | transfer penalty of about 10 in-vehicle minutes; transfer walks up to 300 m |
| `MATSIM_PT_SUB=1` | bus trips routed on bus routes, train trips on the full schedule |
| `MATSIM_PT_CAP=1` | the router skips departures that were full in the last iteration |
| `MATSIM_PT_WW=1` | waiting and walking count as two in-vehicle minutes |
| `MATSIM_PT_RADIUS=1600` | walk search radius for transit stops, in metres |
| `MATSIM_PT_CAPNOISE=0.975` | capacity of sampled transit vehicles: 97.5 % Poisson quantile |

The settings are explained on [Traffic assignment](../model-design/assignment.md) and
[Public transit](../model-design/transit.md).

## The pipeline

`glatsim chain` runs the orchestrator (`pipeline/run_chain.py`) with resumable bookkeeping (a marker per stage, a
registry of completed stages and one log per stage):

| Stage | Command |
|---|---|
| Land-use step | `glatsim chain silo-step Y0 Y1 [--skims TAG]` |
| Activities | `glatsim chain daymap Y [--skims TAG] [--silo-scen NAME]` |
| MATSim plans | `glatsim chain matsim-pop Y [--no-gateways]` |
| Assignment | `glatsim chain matsim Y NETWORK SEED [--toll FILE] [--plans FILE]` |
| Skims from MATSim | `glatsim chain skims Y [--seeds a,b]` |
| Full loop with feedback | `glatsim chain loop [--max-inner 3]` |
| Smoke test (1 % sample) | `glatsim chain test` |
| Status | `glatsim chain status` |

Global options: `--sample --iterations --threads --xmx --silo-xmx --seed --dry-run --force`.

!!! note "Feedback loop"
    `glatsim chain loop` feeds MATSim travel times back to land use and activities in two-year steps. The validation
    runs use fixed skims.

## Re-estimate a model

```bash
glatsim estimate list
glatsim estimate residential_puma --check   # log-likelihood at the published estimates
glatsim estimate residential_puma           # full estimation and comparison with the published estimates
```
