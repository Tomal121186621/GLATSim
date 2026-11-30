# SILO engine changes

GLATSim runs on SILO ([msmobility/silo](https://github.com/msmobility/silo)), commit `3066ca9`. Its changes are
shipped as `landuse/engine/silo_changes.patch` (modified files) and `landuse/engine/src/` (new files at
their package paths).

## Classes

| Class | Module | Status | Role |
|---|---|---|---|
| `ReslocModel` | useCases/maryland | changed | residential location; with `resloc.twolevel=true` it uses the two-level model |
| `ReslocTwoLevel` | useCases/maryland | new | two-level model: PUMA (market size, own-race share, vacancy rule), then dwelling among 30 vacant dwellings; income floor `resloc.income.floor` |
| `ReslocProperties` | useCases/maryland | changed | reads the `resloc.*` keys |
| Utility and verifier classes | useCases/maryland | new | utilities of the estimated residential and car-ownership models, shared by engine and verifier |
| `CarOwnershipModelMd`, `CarOwnershipRespec` | useCases/maryland | changed, new | 0/1/2/3+ car logit with coefficients from file, licence terms; cars chosen again when size, workers or licence holders change |
| `DriversLicenseModelMd` | useCases/maryland | new | licences by age and area, employed persons first; in-migrants keep their licence |
| `DeathStrategyMd` | useCases/maryland | new | life table from a file |
| `SchoolChoiceMd` | useCases/maryland | new | K–8, high-school and college location logits |
| `SchoolDataMd`, `EducationModelMd` | useCases/maryland | changed | school seats: release at the start of the year, hard K–12 limit, college not a limit; exit from school by age |
| `LeaveParentHhModelImpl` | siloCore | changed | leaving home from 18; own household by age band, employment and licence |
| `PricingModelImpl` | siloCore | changed | observed yearly change of housing costs |
| `InOutMigrationImpl` | siloCore | changed | gross in-migration; age structure of the county control |
| `JobDataManagerImpl` | siloCore | changed | vacant-job workplace choice with the estimated model; income groups from `choice.income.group.bounds` |
| `JobDataProperties` | siloCore | changed | `job.choice.*`, `job.search.impedance.file` |

Main class: `de.tum.bgu.msm.run.SiloMstm`. The switches of the final runs are collected in `landuse/run/adopted_settings.sh`
([Configuration](../inputs-outputs/configuration.md)).

## Build and run

```bash
mvn compile -pl siloCore,extensions/schools,useCases/maryland
bash landuse/run/run_silo.sh landuse/run/<scenario>.properties 24g
```

`run_silo.sh` uses JDK 21, puts the compiled modules and `landuse/run/classpath.txt` on the class path and logs to
`run/logs/<scenario>.log`.

## From estimates to engine files

| Script | Writes |
|---|---|
| `estimation/package/SILO/01_residential_puma`, `02_residential_dwelling` | `residential_puma_coefficients.csv`, `residential_dwelling_coefficients.csv` (income floor 10,000) and the PUMA and zone files |
| `estimation/package/SILO/04_car_ownership_rts` and the shift of the constants to the ACS shares | `car_ownership_licence_coefficients.csv`, `car_ownership_licence_region_constants.csv` |
| `estimation/development/workplace_choice/w13_*.py` | `workplace_choice_coefficients.csv` |
| `estimation/development/other_locations/l11_export_silo.py` | `school_location_coefficients_{k8,hs,college}.csv` and the school data files |
| `coefficients/write_zone_attributes.py` | zone attributes |

Checks: `landuse/checks/check_*.py` recompute utilities in the engine and compare them with $X\beta$ from the estimation;
the engine verifiers are switched on with system properties (see `landuse/engine/README.md`).

## Adding a model

1. Estimate it and write its coefficients to a CSV in `landuse/engine_inputs/`.
2. Read the file in a properties class and add a switch key.
3. Implement the utility in a pure class, so the engine and a verifier share it.
4. Add a unit check that compares engine utilities with the estimation.
