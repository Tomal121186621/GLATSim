# Activities

DAYMAP (Daily Activity Model for Agent Plans) is tested as TASHA was (Roorda, Miller and Habib, 2008), with the
hold-out half of the travel survey in the place of a second survey year, and with independent sources for 2024.

!!! note "Results with the final runs"
    The models changed after the last published results. The results of this page will be posted when the final runs
    are complete: three independent chains (seeds 1 to 3) of land use 2016–2024, activities and traffic of 2024.

## Estimation and validation strategy

TASHA was estimated on the 1996 Transportation Tomorrow Survey of Toronto and validated on the 2001 survey, a
different year. No regional travel diary has been collected in Baltimore and Washington since the 2017/18 Regional
Travel Survey, so DAYMAP replaces the second survey year with a split of the households and with independent sources
for the forecast year.

| | TASHA (Roorda et al., 2008) | DAYMAP |
|---|---|---|
| Estimation data | Toronto travel survey, 1996 | Regional Travel Survey 2017/18, estimation half (10,889 households) |
| Verification | Same survey, same households | The model run on the observed households of the estimation half |
| Validation | Toronto travel survey, 2001 | Hold-out half (10,899 households), drawn at random by home county and household size, used in no estimation or calibration step |
| Forecast year | 2001 households | The 2024 population of the land-use model against ATUS 2021–24 time use, the ACS 2024 commute and LODES flows |
| Measures | Start time, duration by start hour, trips per chain, distance by start hour; Kolmogorov–Smirnov statistic on hourly values | The same four, the same statistic; plus activities, distances and modes by type |

Every distribution, frequency and coefficient of DAYMAP comes from the estimation half; none is adjusted to the
hold-out half or to 2024 data.

## What is compared

| Topic | Model output | Observed |
|---|---|---|
| Activity generation | Activities per person by type | Survey hold-out half |
| Timing | Start times and durations by activity type | Survey hold-out half; ATUS 2021–24 |
| Tours | Trips per home-based chain | Survey hold-out half |
| Distances | Trip length by purpose | Survey hold-out half |
| Modes | Trips by mode; mode to work | Survey hold-out half; ACS 2024 |
| Commuting | County-to-county flows of workers | ACS; LODES |

The work-at-home shares of 2024 are an input of the 2024 runs and are not compared.
