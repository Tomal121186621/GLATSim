#!/bin/bash
# Adopted SILO setup of the final runs. Source this file, then run the seeds with
#   OOS_SPEC=respec OOS_SET="$ADOPTED_SET" SILO_MICRODATA=v8 python landuse/run/run_seeds.py <n_seeds> [parallel]
# (and CAL_SET="$ADOPTED_SET" for landuse/calibration/calibrate_moveshift.py).
# Contents:
#   residential location  two levels (PUMA, then dwelling); market size = dwelling stock x turnover; PUMA vacancy rule on; own-race
#                         share of the PUMA updated every year; income floor 10,000 (the coefficient files are estimated with it)
#   car ownership         household and location terms from the ACS, licence terms from the travel survey; constants shifted to the
#                         ACS car shares of the 2016 base; every zone takes the attributes of its PUMA
#   workplace choice      24 terms, job.choice.size = jobs; income groups at the bounds of the survey classes (2016 $)
#   school location       K-8, high school, college; seats released at the start of the year; K-12 seats a hard limit, college not
#   licences              new licences to employed persons first; in-migrants keep the licence of the household they are copied from
#   demography            leaving home from 18, own household by age band, employment and licence; United States life table 2017;
#                         exit from school by age up to 64
#   housing               observed yearly change of the real housing cost by dwelling type; building permits by county, Maryland
#                         and the regions outside it; structural vacancy 2016
#   population control    end of year, until no vacancy; gross in-migration; age structure of the Maryland counties
# Calibrated adjusters: landuse/calibration/calibrated_parameters.json (recalibrated before the final runs).
# The files named below are the ones in landuse/engine_inputs; copy them to WORKSPACE/2_silo/input (`glatsim sync`). The population and
# job control totals (input/assumptions/*_v8.csv) and the base-year microdata (SILO_MICRODATA=v8) are built by landuse/inputs/base_year.
# The engine must be built with landuse/engine (patch and sources); SILO_CP_PREPEND is not needed then.
export SILO_MICRODATA=v8
ADOPTED_SET="resloc.region.vacancy.availability=true;drivers.license.targets.file=input/drivers_license_targets_md.csv"
ADOPTED_SET="$ADOPTED_SET;car.ownership.coefficients.file=input/car_ownership_licence_coefficients.csv;car.ownership.region.constants.file=input/car_ownership_licence_region_constants.csv;car.ownership.respec.location.file=input/car_ownership_puma_attributes.csv"
ADOPTED_SET="$ADOPTED_SET;population.control.total.by.region.file=input/assumptions/populationControlTotalByRegion_v8.csv;job.control.total=input/assumptions/jobControlTotals_qcew_v8.csv"
ADOPTED_SET="$ADOPTED_SET;structural.vacancy.file=input/structural_vacancy_2016.csv;population.control.end.of.year.only=true;pricing.after.population.control=true;population.control.inmigration.rate.file=input/inmigration_rate_2014_18.csv"
ADOPTED_SET="$ADOPTED_SET;resloc.puma.vacancy.availability=true;resloc.county.vacancy.factor=false;resloc.race.share.fixed2016=false;population.control.until.no.vacancy=true;resloc.marketsize=stock_turnover;resloc.turnover.file=input/residential_puma_turnover.csv"
ADOPTED_SET="$ADOPTED_SET;resloc.twolevel.puma.zone.file=input/residential_puma_zones.csv;resloc.twolevel.mig.zone.file=input/residential_migration_puma_zones.csv;resloc.twolevel.zone.attributes.file=input/residential_twolevel_zone_attributes.csv;resloc.twolevel.puma.adjacency.file=input/residential_puma_adjacency.csv"
# the two coefficient files and the income floor belong together (both levels are estimated with the floor 10,000)
ADOPTED_SET="$ADOPTED_SET;resloc.twolevel.puma.coefficients=input/residential_puma_coefficients.csv;resloc.twolevel.dwelling.coefficients=input/residential_dwelling_coefficients.csv;resloc.twolevel.zone.core.file=input/residential_zone_core_city.csv;resloc.income.floor=10000"
ADOPTED_SET="$ADOPTED_SET;resloc.twolevel=true;job.choice.coefficients.file=input/workplace_choice_coefficients.csv;job.choice.size=jobs;choice.income.group.bounds=33856,72550,145099"
# school location: the engine's switch value is respec1118 (a name in SchoolDataMd.java); coefficient files by property
ADOPTED_SET="$ADOPTED_SET;school.choice.model=respec1118;school.seat.release=true;school.seat.release.yearstart=true;school.college.capacity.hard=false;school.choice.coef.k8=input/school_location_coefficients_k8.csv;school.choice.coef.hs=input/school_location_coefficients_hs.csv;school.choice.coef.college=input/school_location_coefficients_college.csv"
# school location data files (written by estimation/development/other_locations/l11_export_silo.py; not in engine_inputs)
ADOPTED_SET="$ADOPTED_SET;school.choice.records.file=input/school_location_records.csv;school.choice.inboundary.file=input/school_location_inboundary.csv;school.choice.zone.attributes.file=input/school_location_zone_attributes.csv"
# demography, licences, housing costs, population control
ADOPTED_SET="$ADOPTED_SET;education.working.students=true;demographics.education.transitions.file=input/education_transitions.csv;drivers.license.allocation=employed_first;drivers.license.inmigrants=keep"
ADOPTED_SET="$ADOPTED_SET;demographics.leave.parents.min.age=18;demographics.leave.parents.alone.file=input/leave_parents_alone.csv;demographics.death.table.file=input/death_rates_us2017.csv"
ADOPTED_SET="$ADOPTED_SET;pricing.observed.index.file=input/housing_cost_index_observed.csv;population.control.age.by.region.file=input/population_age_control.csv"
export ADOPTED_SET
