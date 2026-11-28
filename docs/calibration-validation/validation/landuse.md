# Land use

The land-use model is calibrated on 2017–2020 and tested **out of sample on 2021–2024** against observed data. The
model result is the mean of the three chains; their range is shown with it.

!!! note "Results with the final runs"
    The models changed after the last published results. The results of this page will be posted when the final runs
    are complete: three independent chains (seeds 1 to 3) of land use 2016–2024, activities and traffic of 2024.

## What is compared

| Topic | Model output | Observed |
|---|---|---|
| Population by county | Persons of each year | Census Bureau county estimates (imposed: consistency check) |
| Age structure | Persons by age, Maryland counties | Census Bureau county estimates by age (imposed for Maryland counties) |
| Households | Household size and composition | ACS |
| Car ownership | Households by cars, Maryland and by county | ACS |
| Income | Households by income class | ACS |
| Events | Births, marriages, divorces, leaving home (calibrated on 2017–20; tested on 2021–24) | Census components of change; ACS |
| Moves | Persons who moved in the last year; mover flows between counties | ACS; county-to-county migration flows |
| Housing | Dwellings, vacancies, housing costs | Building permits; ACS |
| Jobs and commuting | Employment; county-to-county commuting flows; District of Columbia share of Maryland workers | LODES; ACS county-to-county commuting flows |
| Race and ethnicity | Householders by county | ACS 2020–24 |

The calibrated adjusters are on [Calibration](../calibration.md); the estimated models on
[Estimated models](../estimates/landuse.md).
