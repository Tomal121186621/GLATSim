# Calibration

Calibration is confined to the land-use model: the demographic adjusters and the constants of car ownership. The
calibration window is **2017–2020**; the years **2021–2024** are kept for the out-of-sample test. Traffic counts play
no role.

## Demographic adjusters

Five adjusters scale event rates of SILO: births, marriages, divorces, the shift \(a_m\) of the moving decision and
leaving the parental home. In each round the model is run from 2016 to 2020 and every adjuster is updated by the
damped ratio

\[
\theta^{(k+1)} = \theta^{(k)} \big(y^{\text{obs}} / y^{\text{model}}\big)^{\omega},
\]

where \(y\) are the window means of 2017–2020 and \(\omega = 0.8\) is a damping exponent. The rounds stop when every
measure is within 2 % of its target (0.5 % for the share living with parents).

| Adjuster | Measure matched |
|---|---|
| Births | Births per woman aged 15 to 50 |
| Marriages | New marriages as a share of adults |
| Divorces | Divorces as a share of married persons (widowhood excluded) |
| Moves | Share of persons aged one and over who moved in the last 12 months |
| Leaving home | Share of adults aged 18 to 34 living with their parents: the share of the 2016 base population plus the observed change to 2017–2020 |

Targets come from the Census components of change and the ACS PUMS.

The adjusters are then frozen, and the model is run from 2016 to 2024. The calibrated values and the fit of each
adjuster will be posted with the final runs.

## Car ownership constants

The licence terms and constants of car ownership are estimated on the travel survey, which has fewer households
without a car than the ACS. The three constants (one, two, three or more cars) are shifted until the model, applied to
all households of the 2016 base population, reproduces the ACS car shares: one shift for Maryland, one for the District
of Columbia and one for the other states. No county or zone constant is used
([model design](../model-design/landuse.md#car-ownership)).

## District of Columbia workplace term

The travel survey has more Maryland workers commuting to the District than the ACS, and the estimated workplace model
reproduces the survey. The District term is not calibrated: its estimate (0.83) is used without a shift, so the
District share of Maryland workers remains a test against the ACS.

## Not calibrated

- DAYMAP (Daily Activity Model for Agent Plans) is applied without frequency factors or constant adjustments.
- Residential location, workplace choice and school location are applied as estimated.
- The transit router's weights for waiting, walking and transfers are taken from the literature.
- The road network is not calibrated to counts.
