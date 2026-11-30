# Land use

!!! abstract "At a glance"

    | | |
    |---|---|
    | **Engine** | SILO (Simple Integrated Land Use Orchestrator), Java, with GLATSim's estimated models |
    | **Code** | `landuse/` (inputs, engine changes, calibration, runs) |
    | **Time step** | One year, 2016 → 2024 |
    | **Agents** | Households, persons, dwellings, jobs |
    | **Sensitive to** | Car travel times and accessibility, housing costs and supply, vacancies, jobs by zone, incomes, demographic rates |
    | **Produces** | Population, dwellings and jobs of every year |


The land-use stage runs on **SILO** (Simple Integrated Land Use Orchestrator), an open-source agent-based land-use
model. It advances households, persons, dwellings and jobs in **annual steps from 2016 to 2024**. GLATSim keeps the
SILO engine and replaces its behavioural models with models estimated for this region.

## What happens in a simulated year

1. **Demography:** births, deaths, marriages, divorces, leaving the parental home, ageing.
2. **Employment and jobs:** jobs follow LODES by zone and type (QCEW for 2024); employment is aligned each year to
   the ACS rates by state, age and sex. Persons who look for a job choose among vacant jobs with the workplace model.
3. **Moving:** each household decides whether to search for a new dwelling; searching households choose a PUMA,
   then a dwelling in it.
4. **Construction and prices:** new dwellings follow the building permits of each county; housing costs follow the
   observed change of the real monthly cost by dwelling type.
5. **Car ownership:** new households and households whose size, workers or licence holders changed choose their cars.
6. **Control totals:** the population of every county is held to its synthetic 2016 population times its growth in
   the Census Bureau's annual county estimates.

Migration is open among 44 counties.

## Residential location

A moving household chooses a **PUMA**, then a **dwelling** within it. Both levels are estimated on ACS PUMS movers of
2014–2018 (15,163 in estimation, 3,820 held out). The utility of PUMA \(p\) is

\[
U_p = IV_p + \beta_M \ln M_p + \boldsymbol{\beta}^{\top}\mathbf{x}_p, \qquad
IV_p = \ln \frac{1}{200}\sum_{d \in S_p} \exp V_d ,
\]

where \(V_d\) is the utility of dwelling \(d\) and \(S_p\) holds 200 dwellings drawn at random from the PUMA; the
inclusive-value coefficient is held at 1. The market size \(M_p\) is the PUMA's dwelling stock times a fixed turnover
rate, so it changes only with construction and demolition.

| Level | Alternatives | Variables |
|---|---|---|
| PUMA (14 parameters) | The 97 PUMAs of the zone-system area | Market size; car time from the previous home (no effect below 20 min); inside and bordering the previous migration area; same state; commute of the workers; crime × children; ln dwelling density, also × single-person household, × oldest member under 35 and × ln income; share of dwellings in DC or Baltimore City; own-race share |
| Dwelling (18 parameters) | Chosen dwelling and 29 drawn from the PUMA | Cost above 30 % of income; ln monthly cost; bedroom shortfall and excess (need = household size, at most 5); built in the last five years; structure type; each also × ln income |

**Income and housing cost.** The dwelling utility has two cost terms. *Affordability* is the share of income spent on
housing above 30 %, the cost-burden threshold of the U.S. Department of Housing and Urban Development:

\[
\text{burden}_d = \max\!\Big(\min\!\big(12\, c_d / \max(y, \$10{,}000),\ 3\big) - 0.3,\ 0\Big),
\]

with \(c_d\) the monthly cost and \(y\) the annual household income. *Quality* is ln monthly cost: once the burden is
in the model, a higher cost stands for a better dwelling. Income enters every interaction as
\(\ln(\max(y, \$10{,}000) / \$68{,}500)\); \$68,500 is the median income of the estimation movers. The income floor
of \$10,000 is the same in estimation and in the simulation.

**Race.** The own-race share is the share of the PUMA's households whose householder is of the race category of the
mover's householder (white, Black, Hispanic, other). It is recomputed every simulated year. It describes where
households of each group move; preference, discrimination, steering and history cannot be separated with these data.
Of the other models, only school location uses race.

**In the simulation.** The vacant dwellings of every PUMA are counted exactly. A PUMA is available while it has a
vacant dwelling, and its weight is multiplied by \(\min(1, v_p / v_p^{2016})\), its vacancy rate relative to 2016. The
household draws a PUMA, chooses among 30 of its vacant dwellings, and moves only if that dwelling beats its current
one.

## Moving decision

A household decides once a year whether to search:

\[
P(\text{search}) = 1 - \frac{1}{1 + a_m \exp\big[g - g_0 - 0.982\,\ln(1 + \text{years})\big]} ,
\]

with \(g\) the expected gain in utility from a search (the PUMA log-sum minus the utility of the current dwelling),
\(g_0\) the gain in the first year of tenure and *years* the time in the dwelling. The shift \(a_m\) is calibrated.

## Car ownership

A multinomial logit over 0, 1, 2 and 3 or more cars, in two stages:

1. **Household and location terms** come from 91,348 Maryland households of the ACS PUMS 2014–2018: workers, persons
   aged 16+, children, single-person household, the age of the oldest member and its square, piecewise ln income,
   dwelling type, the dwelling density of the PUMA, the non-work accessibility gained from a car and a Baltimore City
   term. The ACS does not record driving licences.
2. **Licence terms** come from the Maryland households of the 2017/18 Regional Travel Survey, which records cars and
   licences. The ACS utility is kept with one scale, and the model adds constants and terms for the number of
   licensed persons aged 16+ in the household (none, two, three or more; one is the reference) and for the persons
   aged 16+ without a licence.

\[
U_a = \mu V_a^{\text{ACS}} + c_a + \boldsymbol\lambda_a^{\top}\,\mathbf{l}_n , \qquad a = 1, 2, 3{+}\ \text{cars}
\]

The survey has fewer households without a car than the ACS. The three constants are therefore shifted until the model
reproduces the ACS car shares of the 2016 base population, with one shift for Maryland, one for the District of
Columbia and one for the other states. A household chooses its cars again when its size, its workers or its number
of licence holders changes.

## Workplace choice

A worker \(n\) living in zone \(h\) chooses workplace zone \(j\):

\[
V_{nj} = \mu\ln N_{j} + \big(\beta_t+\boldsymbol\beta_{t}^{\top}\mathbf x_{n}\big)t_{hj}
 + \beta_{l}\ln(1+t_{hj}) + \boldsymbol\beta_z^{\top}\mathbf z_{hj} + \boldsymbol\gamma^{\top}\mathbf s_{nj}
\]

where \(N_{j}\) are the jobs of zone \(j\) (retail, office, industrial and other, equal weights), \(t_{hj}\) the AM-peak
car time with slopes that vary by person variables (sex, age, income group, licence, household size, rural home, no
car in the household), \(\mathbf z_{hj}\) boundary terms (same zone, other county, other state) and a District of
Columbia workplace term for homes outside the District, and \(\mathbf s_{nj}\) job-mix and high-wage shares interacted
with person variables. Estimated on 9,707 workers with the chosen zone and 99 sampled zones (24 parameters):

- the time slope is −0.070 per minute for the mean worker; women are 23 % more time-sensitive;
- the preference for high-wage zones rises with income, from 0.64 in the lowest income group to 3.29 in the highest;
- the District term (0.83) is used as estimated, without a shift;
- hold-out log-likelihood: −4.811 per worker over all 1,587 zones with jobs.

The income groups are the classes of the survey: under \$35,000, \$35,000–75,000, \$75,000–150,000 and \$150,000 or
more (survey dollars); the simulation uses the same bounds in 2016 dollars. From 2017 on, every job search uses this
model. In the simulation the choice set of a job seeker is the zones with a vacant job; in estimation it is all zones
with jobs ([limitations](../calibration-validation/limitations.md)).

## Demographic events and other components

| Component | Rule | Source |
|---|---|---|
| Births, marriages, divorces | SILO rates by age, scaled by calibrated factors | Census components of change; ACS |
| Deaths | Life table by age and sex | United States life table 2017 (NCHS) |
| Leaving the parental home | From age 18; rate scaled by a calibrated factor. A leaver forms an own household in proportion to the share living alone among base-year singles of the same age band, employment and licence | ACS PUMS; 2016 base population |
| Partner matching | Assumed distance decay | — |
| Employment | Aligned each year to rates by state, age and sex | ACS |
| Jobs | By zone and type | LODES; QCEW for 2024 |
| Incomes and job changes | SILO engine and its inputs | — |
| Construction | Dwellings added by county | Building permits, Maryland counties and the regions outside Maryland |
| Housing costs | Yearly change of the real monthly cost by dwelling type | ACS |
| Population control | County totals; households that arrive or leave are drawn so that the Maryland counties follow the age structure of the estimates | Census Bureau county estimates |
| In-migrants | Copies of resident households of the region, with their licences | ACS in-migration rates 2014–18 |
| Driving licences | Licence rate by age and area (Baltimore City, the other five study counties, the rest of Maryland). Each year the new licences of an area and single year of age move the cohort to the next age's rate; they go first to employed persons. Nobody loses a licence | Travel survey, estimation half |
| School enrolment | Holding a school seat; a student who takes a job keeps the seat. Exit rates by age up to 63; everyone leaves after 64 (assumption). Seats of students who change band or leave are freed at the start of the year | ACS 2014–18 enrolment by age |

Full estimates of all land-use models are in [Estimated models](../calibration-validation/estimates/landuse.md); the
estimation code is in the [estimation package](../developers/estimation-package.md).
