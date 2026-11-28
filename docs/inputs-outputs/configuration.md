# Configuration

Each engine reads one properties file. The keys below are the ones that switch on MILES's models; the values are
those of the final runs. The SILO settings of the final runs are collected in `landuse/run/adopted_settings.sh`, and
`miles landuse …` sets the model switches for you.

## Land use (SILO)

Written by `landuse/run/write_properties.py <scenario> <start> <end> [skim_years] [seed] [spec]`.

=== "General"

    | Key | Value |
    |---|---|
    | `base.year`, `start.year`, `end.year` | 2016, 2016, 2024 |
    | `random.seed` | 1 to 3 |
    | `number.of.threads` | 12 |
    | `travel.time` | `SKIM` (fixed skims) |
    | `auto.peak.sov.skim.2016` | `auto_peak_time.csv.gz` |
    | `transit.peak.time.2016` | `transit_peak_time.csv.gz` |
    | `household.file.ascii` … `job.file.ascii` | the 2016 base `hh`, `pp`, `dd`, `jj` |

=== "Residential location"

    | Key | Value |
    |---|---|
    | `resloc.twolevel` | `true` (PUMA, then dwelling) |
    | `resloc.twolevel.puma.coefficients` | `input/residential_puma_coefficients.csv` |
    | `resloc.twolevel.dwelling.coefficients` | `input/residential_dwelling_coefficients.csv` |
    | `resloc.twolevel.puma.zone.file`, `resloc.twolevel.mig.zone.file` | zones of each PUMA and migration PUMA |
    | `resloc.twolevel.zone.attributes.file`, `resloc.twolevel.zone.core.file` | zone attributes; DC and Baltimore City zones |
    | `resloc.twolevel.puma.adjacency.file` | PUMA adjacency |
    | `resloc.marketsize`, `resloc.turnover.file` | `stock_turnover`; turnover rate by PUMA |
    | `resloc.puma.vacancy.availability` | `true` (PUMA weight scaled by its vacancy rate relative to 2016) |
    | `resloc.race.share.fixed2016` | `false` (own-race shares recomputed every year) |
    | `population.control.until.no.vacancy` | `true` |
    | `resloc.income.floor` | 10000 (income floor of the cost burden and of ln income; the coefficient files are estimated with it) |
    | `resloc.move.duration` | −0.982 |
    | `resloc.iv.dwelling.sample` | 200 |

=== "Car ownership and licences"

    | Key | Value |
    |---|---|
    | `car.ownership.coefficients.file` | `input/car_ownership_licence_coefficients.csv` (household terms from the ACS, licence terms from the survey) |
    | `car.ownership.region.constants.file` | `input/car_ownership_licence_region_constants.csv` (constants shifted to the ACS car shares of 2016) |
    | `car.ownership.respec.location.file` | `input/car_ownership_puma_attributes.csv` (every zone takes the attributes of its PUMA) |
    | `drivers.license.targets.file` | `input/drivers_license_targets_md.csv` (licence rate by age and area) |
    | `drivers.license.allocation` | `employed_first` |
    | `drivers.license.inmigrants` | `keep` (in-migrants keep the licence of the household they are copied from) |

=== "Jobs and schools"

    | Key | Value |
    |---|---|
    | `job.choice.coefficients.file` | `input/workplace_choice_coefficients.csv` (24 terms; District term as estimated) |
    | `job.choice.size` | `jobs` (all job types weighted equally) |
    | `choice.income.group.bounds` | `33856,72550,145099` (the income classes of the survey in 2016 dollars; workplace and school choice) |
    | `job.control.total` | QCEW-based job controls |
    | `employment.types` | `RET,OFF,IND,OTH` |
    | `school.choice.coef.k8`, `.hs`, `.college` | `input/school_location_coefficients_{k8,hs,college}.csv` |
    | `school.seat.release`, `school.seat.release.yearstart` | `true` (seats of leavers and band changers freed at the start of the year) |
    | `school.college.capacity.hard` | `false` (college capacity is not a limit; K–12 seats are) |
    | `education.working.students` | `true` (a student who takes a job keeps the seat) |

=== "Demography and housing"

    | Key | Value |
    |---|---|
    | `demographics.death.table.file` | `input/death_rates_us2017.csv` (United States life table 2017) |
    | `demographics.leave.parents.min.age` | 18 |
    | `demographics.leave.parents.alone.file` | `input/leave_parents_alone.csv` (own household by age band, employment and licence) |
    | `demographics.education.transitions.file` | `input/education_transitions.csv` (exit from school by age) |
    | `pricing.observed.index.file` | `input/housing_cost_index_observed.csv` (yearly change of the real housing cost by dwelling type) |
    | `structural.vacancy.file` | `input/structural_vacancy_2016.csv` |
    | `population.control.total` | `region` (county controls), end of year |
    | `population.control.age.by.region.file` | `input/population_age_control.csv` (age structure of the Maryland counties) |
    | `population.control.inmigration.rate.file` | `input/inmigration_rate_2014_18.csv` |

=== "Calibrated"

    | Key | Adjuster |
    |---|---|
    | `demographics.local.birth.rate.adjuster` | births |
    | `demographics.local.marriage.rate.adjuster` | marriages |
    | `demographics.local.divorce.rate.adjuster` | divorces |
    | `demographics.local.leave.parents.adjuster` | leaving the parental home |
    | `move.or.not.binomial.log.shift.parameter` | shift of the moving decision |

    The adjusters are kept in `landuse/calibration/calibrated_parameters.json`; their values of the final runs are
    posted with those runs ([Calibration](../calibration-validation/calibration.md)).

## Activities (DAYMAP)

Properties of DAYMAP (Daily Activity Model for Agent Plans), written by `activity/write_properties.py <name> <silo_scenario> <year> [sample] [skims]`; the switches of the
coefficient set (`activity/parameters/run_params.csv`) are appended.

| Key | Value | Meaning |
|---|---|---|
| `tasha.generation` | `true` | survey-distribution generation and scheduling |
| `tasha.dir` | `coef/tasha` | distributions, scheduler parameters, return-home, outing and transit-leg models |
| `dest.choice.model` | `mnl` | estimated destination and stop models |
| `dest.mnl.file` | `dest_choice_mnl.csv` | their coefficients |
| `mode.choice.model` | `tour_nl` | tour mode choice, nested or multinomial |
| `mc.coef.file` | `tour_mode_choice.csv` | its coefficients by segment |
| `mc.vot.share` | 0.5 | value of time = 0.5 × hourly household income |
| `mc.car.allocation` | `tasha` | household car allocation |
| `mc.joint.rule`, `mc.joint.model` | `representative`, `group` | joint-tour mode |
| `mc.park.share.file` | `parking_paid_share.csv` | paid-parking share by area |
| `mc.transit.prior` | `false` | bus and train only with a routed transit path |
| `tasha.location.start.shared` | `true` | one start draw for the location model and the schedule |
| `pop.cars.3plus.expand` | `true` | households with 3 or more cars draw 3, 4, 5 or 6 by persons aged 16+ |
| `workplace.silo` | `true` | workplaces from the land-use model |
| `sample.fraction` | 0.1 | share of households simulated |
| `number.of.threads` | 12 | |
| `auto.toll` | 0 | |

The seed is set with `-Dabit.seed=N`; the work-at-home shares of the simulated year with the environment variable
`ABIT_ATTENDANCE_FILE` (columns `countyfips,p`).

## Assignment (MATSim)

The runner builds its configuration in code; each run writes the resolved `output_config.xml`.

```bash
java -Xmx32g -Dseed=1 -Dthreads=12 -Dincome.vot.form=usdot -cp baltimore-matsim-1.0.jar \
     de.umd.matsim.RunBaltimoreToll <network> <plans> <schedule> <vehicles> <outDir> <iterations> <flowCap> [storageCap] [tollFile|NONE]
```

| System property | Default | Meaning |
|---|---|---|
| `seed`, `threads` | 4711, 8 | random seed, threads |
| `modechoice` | false | modes fixed from the activity model |
| `reroute.weight`, `tam.weight`, `tam.range` | 0.15, 0.10, 1800 s | re-routing and departure-time mutation |
| `income.vot.form` | `power` (`usdot` in the runs) | value of time per person |
| `vot.share`, `vot.hours`, `vot.income.floor` | 0.5, 2080, 5000 | value of time = 0.5 × income / 2,080, income at least \$5,000 |
| `asc.car`, `asc.pt`, `asc.ride`, `asc.walk`, `asc.bike` | | mode constants of the scoring |
| `walk.maxdist`, `bike.maxdist` | 2000 m, 5000 m | |
| `trucks` | false | optional truck layer |

Transit settings of the final runs, set by `pipeline/run_chain.py` from environment switches
([Run the chain](../get-started/running.md#7-traffic-assignment-matsim-2024)):

| System property | Value | Meaning |
|---|---|---|
| `pt.lineswitch`, `pt.beeline` | −0.13, 300 | transfer penalty (about 10 in-vehicle minutes); transfer walks up to 300 m |
| `pt.submodes` | true | bus or train as chosen in DAYMAP |
| `pt.search.radius`, `pt.extension.radius` | 1600, 200 | walk search for transit stops, metres |
| `pt.capacity.routing` | true | the router skips departures that were full in the last iteration |
| `pt.waiting`, `pt.walk` | −0.78, −0.78 | waiting and walking at two in-vehicle minutes (utils/h on top of performing) |
| `scoring` | `milesday` | travel scored with the generalised cost of the work tour-mode model |

Chain settings: flow capacity = sample (0.1), storage capacity = sample^0.75 (0.178), 100 iterations.
