# Synthetic population

The synthetic population of 2016 is compared with three sets of observed data: the ACS PUMS 2014–2018 of Maryland, the
**held-out test split** of the PUMS 2012–2016 sample (households set aside before training and never used to fit the
generator), and the ACS PUMS 2014–2018 of all 96 PUMAs of the six states. Persons by age and sex and the household count
of each PUMA are controlled ([model design](../../model-design/population.md)); the other attributes are not.

!!! note "Results with the final runs"
    The base population was rebuilt after the last published results (households fitted to the ACS controls, cars
    assigned to the ACS joint distribution of cars, workers and persons aged 16+). The figures and tables of this page
    will be redrawn on the current base population and posted with the final runs.

## What is compared

| Level | Observed | Measure |
|---|---|---|
| Maryland | ACS PUMS 2014–18 | Distributions of age, employment status, household size, cars, household income, dwelling type and tenure (TVD); home-to-work car time against the travel survey |
| Held-out households | PUMS 2012–16 test split | Single attributes (TVD); pairs of 13 attributes and three-way person tables (SRMSE against the sampling floor); share of observed attribute combinations that are generated |
| PUMAs, six states (96) | ACS PUMS 2014–18 | Share of PUMA × attribute-class cells within ±5 percentage points; slope of model on observed |
| Maryland PUMAs (44) | ACS PUMS 2014–18 | Household size; size by cars; income by cars |
| Counties (24) | ACS PUMS 2014–18 | TVD by county and variable ([County view](county.md)) |

| Measure | Used for | Meaning |
|---|---|---|
| **TVD**, percentage points | a distribution (the classes add up to 100 %) | share of the population that would have to change class to match the observed |
| **SRMSE** | cells of a one-, two- or three-way table | root-mean-square difference of the cell shares divided by the mean cell share |

The sampling floor is the SRMSE between two random halves of the test split: a generator cannot be expected to be
closer to the test split than a second sample of the same population.
