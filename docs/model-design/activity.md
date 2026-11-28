# Activities (DAYMAP)

DAYMAP is the Daily Activity Model for Agent Plans, the activity model of MILES.

!!! abstract "At a glance"

    | | |
    |---|---|
    | **Engine** | DAYMAP, Java, built on the ABIT code base |
    | **Code** | `activity/` (coefficients, run scripts, Java source) |
    | **Estimated on** | 2017/18 Regional Travel Survey, estimation half |
    | **Models** | 3,946 survey distributions, 13 location and tour-formation logits, 7 mode-choice models |
    | **Inputs of the simulated year** | Population, cars, jobs and schools from the land-use model; work-at-home shares by county |
    | **Sensitive to** | Car and transit times and costs, parking, zone attributes, household composition, cars and licences |
    | **Produces** | One weekday plan per person: activities, locations, times, modes |


**DAYMAP** generates, schedules and locates the activity episodes of every person for one weekday and assigns
their tour modes. Work and school episodes go to the job and school the person holds in the land-use model; every
other episode is located by an estimated model. All distributions and parameters come from the estimation half of
the travel survey, and **no calibration factor is applied**. A run is a function of its inputs and its seed: two
runs with the same seed give the same plans.

<figure markdown>
  ![](../assets/img/activity_flow.png)
  <figcaption>How the estimated parts of DAYMAP work together. Yellow: survey distributions; blue: estimated logit models; green: household rules; grey: inputs; red: output.</figcaption>
</figure>

## Lineage

DAYMAP is built on the code base of the ABIT activity-based model of the Maryland set-up and adopts the scheduling
idea of TASHA. Against the original set-up it changes the following:

| Part | What it does |
|---|---|
| TASHA-type generation and scheduling | Episodes drawn from the survey's joint distributions of frequency, start time and duration; scheduled by precedence; household joint activities |
| Conditioning on the day | Frequencies depend on whether a work or school episode is scheduled that day |
| Licence split | Shopping, recreation, accompanying and other frequencies of persons 16+ split by driving licence |
| Joint activities by work or school | Joint frequency, membership and start time depend on the members' work or school that day |
| Pooled primary destination model | One logit for four purposes with purpose scales, over all 1,588 zones |
| Attraction terms | One attraction variable per location model, as its own log term, with ln zone area |
| Stop models | Stops located by their detour and the mode-choice logsum |
| Outings from the workplace | Whether, where and by which mode |
| Return-home model | Whether a person goes home between two out-of-home episodes |
| Re-estimated tour mode models | Time and cost, paid parking, children, stops; four segments; bus and train only with a routed transit path |
| Household car allocation | Overlapping car-driver tours share the household's cars |
| Joint-tour representative | Joint tours take the mode chosen by a household representative with a group-level model |
| Transit leg modes | Mode of each leg of a transit tour |

## Stage 1: generation and scheduling

The number of episodes \(n\), the arrival time \(t\) and the duration \(\delta\) of each person and episode type are drawn
from

\[
P(n \mid \tau, g, h, m, r), \qquad P(t \mid \tau, g, n, e, \sigma), \qquad P(\delta \mid \tau, g, \beta_t, n)
\]

| Symbol | Meaning |
|---|---|
| \(\tau\) | episode type (13, below) |
| \(g\) | person segment (10): worker with a usual workplace, working at home, without a fixed workplace; elementary, middle, high-school and post-secondary student; non-worker; retiree; child under 5 |
| \(h\) | household class (3): single person, several persons without children, with a child under 16 |
| \(m\) | whether a work or school episode is scheduled that day |
| \(r\) | number of episodes of higher precedence on the day (0, 1, 2+) |
| \(e\) | episode index (1, 2, 3+) |
| \(\sigma\) | schedule attribute |
| \(\beta_t\) | start band |

**Episode types, in order of scheduling precedence**

| Code | Episode type |
|---|---|
| WB | Work business: a work episode away from the usual workplace |
| WAHB | Work trip of a person whose usual workplace is home |
| PW | Primary work: at the usual workplace, arriving before 15:00 |
| SW | Secondary work: at the usual workplace, arriving at 15:00 or later |
| RHW | Return home from work (for example, lunch at home) |
| SCH | School, college or daycare |
| JO_REC, JO_OTH | Joint recreation, joint other activity with household members |
| JS | Joint shopping |
| IO_REC, IO_ACC, IO_OTH | Individual recreation, accompanying (drop-off or pick-up), other errand |
| IS | Individual shopping |

The 3,946 distributions are weighted relative frequencies of the estimation half; when a cell is too thin, the model
falls back to a coarser cell. Start times are in 15-minute bins; durations in 5-minute bins up to two hours, then
15-minute bins. Joint episodes are generated once per household, by household composition, workers and whether
members work or attend school that day.

Whether a worker has a usual workplace, works at home or has no fixed workplace is drawn from the survey shares by
age band. Frequencies, start times and durations come from survey distributions and therefore **do not respond to
travel time or cost**.

The scheduler inserts episodes into the day in precedence order, shifts and shortens them to fit, and forms
home-based tours.

### Rules of the generation

| Rule | What it does | Source |
|---|---|---|
| Work attendance | A worker with a usual workplace goes to work on the simulated day with a probability that falls with the work-at-home share of the home county; workers without a driving licence attend less often than licensed workers | Travel survey, estimation half; work-at-home shares by county of the simulated year from the ACS (2024 for the 2024 runs) |
| Cars of the household | The land-use model reports cars as 0, 1, 2 and 3 or more. A household with 3 or more draws 3, 4, 5 or 6 cars by its number of persons aged 16+ | ACS PUMS 2020–24, Maryland |
| One start time per episode | The start time drawn for an episode is read by its location model (time-of-day terms) and is the first start the scheduler tries | — |
| Travel time before the mode is known | Car time between the zones | Car skims |
| Travel time once the mode is known | Each tour is timed again with its modes: car legs with the car time of the period, bus and train legs with the door-to-door transit time, walk legs with 9.1 min + 1.75 min per km and bicycle legs with 10.8 min + 2.05 min per km of zone-to-zone distance | Skims; walk and bicycle minutes fitted to the reported minutes of the survey |
| Short work episodes | A work episode of 30 minutes or less is removed only when the scheduler shortened it or drew it again | The survey has short work episodes |
| Trips after midnight | Kept until the person is home | — |

The work-at-home share is an input of the simulated year, so it is not a validation measure.

## Stage 2: locations and tours

### Main destination of discretionary tours

The main activity of each discretionary tour is located from home with one multinomial logit over the 1,588 zones,
for four purposes (shopping, recreation, accompanying, other errands), estimated jointly with a scale \(\mu_p\) per
purpose:

\[
U_{pj} = \mu_p \Big[ \beta_p \ln(1 + x_{pj}) + f(d_{hj}) + \beta_{g,p}\, GT_{hj} + \boldsymbol\beta_p^{\top}\mathbf z_j
 + \boldsymbol\gamma^{\top} (\ln d_{hj} \times \mathbf w_n) \Big]
\]

\(x_{pj}\) is the one attraction variable of the purpose (retail jobs; school enrolment for accompanying), entered as
its own log term. \(f\) is a piecewise-linear car distance with knots at 1, 2, 5, 10, 20 and 50 km, \(GT_{hj}\) the car
generalised time, \(\mathbf z_j\) zone attributes (intrazonal, ln zone area, land-use mix, high job density, Baltimore
City, the District, other states, county and state boundaries) and \(\mathbf w_n\) person, household, time-of-day and
tour flags interacting with log distance. The mode-choice logsum was tested as the impedance and lost to car time for
every purpose. Estimated on 14,341 tours (61 parameters).

### Stops

Intermediate stops are located in time order by their detour between the previous location \(a\) and the next anchor
\(b\) (the main activity on the way out, home on the way back):

\[
\text{detour}_{j} = d(a,j) + d(j,b) - d(a,b), \qquad LS_j = LS(a,j) + LS(j,b) - LS(a,b)
\]

where \(LS\) is the logsum of the tour mode-choice model of the stop's purpose. One model per stop purpose: shopping,
recreation, accompanying and other errands. As in the main destination model, each has one attraction variable as a
log term (retail jobs for shopping, school enrolment for accompanying). The logsum is computed in estimation exactly
as in the simulation, from the same tour mode coefficients, so the stop models are estimated again whenever the tour
mode models change.

### Other locations

Logits of the same form locate work business (workers with a usual workplace; other persons), the work trips of
persons who work at home (office jobs as attraction), and school and daycare episodes of persons without a school
record (one pooled model, school enrolment as attraction).

### Outings and returns home

- **Outing from the workplace** (binary logit): whether a work episode contains an outing, from work duration,
  arrival time, a CBD workplace and the home–work distance. A location logit places its first stop, and a binary
  logit with 7 parameters decides whether it is walked or keeps the mode of the work tour.
- **Return home** (binary logit): for every pair of consecutive out-of-home episodes, whether the person goes home
  in between, from the detour via home, the distance from home, the episode types, person and household variables
  (including fewer cars than drivers) and the time of day; 33 parameters.

## Stage 3: modes

!!! note "Being estimated again"
    The tour mode models and the transit-leg model are being estimated again with the availability rules of the
    simulation. Their structure is given here; coefficients and values of time will be posted with the final runs.

### Tour mode choice

The main mode of each home-based tour is chosen after its destination and timing are known. Six modes (car driver as
reference, car passenger, bus, train, walk, bicycle) and four segments (work, school, shopping, other):

\[
V_{nm} = \alpha_{sm} + \boldsymbol{\gamma}_{sm}^{\top}\mathbf{z}_n + f_{s}(T_{nm}, C_{nm}) + \lambda_{sm}\, d_n
\]

\(\mathbf z_n\) holds person, household and area-type variables, the paid-parking share at the destination and
whether the tour has stops; \(f_s\) the time and cost of the mode; \(d_n\) the round-trip car distance. The tour
models have no term for fewer cars than drivers, because cars are allocated in the household stage. Race is not used
in any DAYMAP model.

**Bus and train** are available only when both halves of the tour have a routed transit path in the timetable of
their period (train with walk access or, at the home end, drive access). The same rule is used in estimation.

### Household stage

- **Cars:** car-driver tours whose times away from home overlap beyond the household's cars form a conflict set; the
  cars go to the feasible combination with the highest household utility, and a tour without a car takes its
  next-best mode.
- **Joint tours:** a household representative (the oldest member who can drive, otherwise the oldest member) chooses
  the mode with a group-level model for joint shopping and for joint recreation and other tours; when the
  representative drives, the other members ride as car passengers.
- **Transit legs:** a multinomial logit gives the mode of each leg of a transit tour (transit, walk, car passenger,
  car driver, bicycle). Transit is available on a leg only with a routed transit path. Car driver is available only
  when a household car is free over the tour window, the rule under which the model is estimated.

## Output

One weekday plan per person: the sequence of activities with their zone, start and end times, and the mode of each
trip, with bus and train as separate modes. These plans are converted to MATSim plans for the assignment
([assignment](assignment.md)), which keeps the bus or train choice.
