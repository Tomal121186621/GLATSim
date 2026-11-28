# Validation

Every stage is tested on data it was neither estimated nor calibrated on. Following Roorda, Miller and Habib (2008),
**verification** compares a model with the data it was estimated on and **validation** with data used in no estimation
or calibration step. All comparisons are between the model and observed data.

!!! note "Results with the final runs"
    The models changed after the last published results. The results of this page will be posted when the final runs
    are complete: three independent chains (seeds 1 to 3) of land use 2016–2024, activities and traffic of 2024.

| Stage | Tested against |
|---|---|
| [Synthetic population](population.md) | ACS PUMS 2014–18, held-out PUMS test split, travel survey |
| [Land use](landuse.md) | ACS, Census estimates, JOLTS, permits, county flows; out of sample 2021–24 |
| [School location](schools.md) | Survey students, ACS enrolment |
| [Activities](activities.md) | Survey hold-out half; ATUS, ACS 2024, LODES |
| [Traffic](traffic.md) | MDOT SHA 2024 counts, TMAS continuous counts, screenlines, MDOT SHA mileage, transit boardings |
| [County view](county.md) | Synthetic population by county, all 24 Maryland counties |

## Strategy

Each stage is estimated on one set of data and tested on another:

| Stage | Estimated on | Tested on |
|---|---|---|
| Synthetic population | ACS PUMS 2012–16, training split | Held-out test split; ACS 2014–18, Maryland and 96 PUMAs |
| Land use | ACS PUMS movers 2014–18 and households; survey estimation half; calibrated on 2017–20 | Held-out PUMS movers; ACS and Census 2021–24 (out of sample) |
| Schools | Survey estimation half | Survey hold-out half; ACS enrolment |
| Activities | Survey estimation half (10,889 households) | Survey hold-out half (10,899 households); the 2024 population against ATUS, ACS and LODES |
| Traffic | Nothing estimated; network from fixed rules | 2024 counts, continuous counters, screenlines, mileage, boardings |

The 2017/18 Regional Travel Survey is split at random into two halves by household, stratified by home county and
household size. The hold-out half enters no estimation or calibration step. TASHA was validated on a later survey of
the same region; no later diary exists here, so the hold-out half and the 2024 benchmarks take its place
([details](activities.md)). The hold-out half was consulted in the specification search of several models, so its fit
is close to, but not fully, an independent test.

## Measures

| Stage | Measure | Reference in the literature |
|---|---|---|
| Population synthesis | Marginals and joint tables against the PUMS test split (TVD, SRMSE against the sampling floor) | — |
| Land use | County population, employment, vacancies, construction (imposed: consistency checks); event rates, household size, car ownership, moves, commuting flows (tests) | — |
| Location choice | Hold-out log-likelihood; trip-length distribution (Kolmogorov–Smirnov); shares by area | FHWA (2010) |
| Activities | Activities by purpose; start-time and duration profiles; trips per chain | Roorda et al. (2008) |
| Assignment | Weekday volumes by facility and volume group; hourly counts; screenlines | FDOT (2008); Wegmann (2016); DfT |

TVD: total variation distance, the share of the population that would have to change class to match the observed
distribution; SRMSE: standardised root-mean-square error.

## What the comparisons can and cannot show

- **Traffic** is compared as model over count: the assignment carries the synthetic persons' trips only, without
  trucks, commercial vehicles and traffic from outside the model area, so volumes below the counts are expected.
- **Transit boardings** of 2024 are lower than in the survey years 2017/18 on which travel behaviour is estimated.
- **Work-at-home** shares of 2024 are an input and are not a test.

These and the other limits of the model are on [Known limitations](../limitations.md).
