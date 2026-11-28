# Known limitations

What the model does not do, and where its data fall short. Limitations that are measured against observed data in the
final runs are reported with those results on the [validation pages](validation/index.md).

## Scope of the simulated traffic

**No trucks and no through traffic.**
: The assignment carries the trips of the synthetic persons of the model area. Trucks, commercial vehicles, visitors
  and traffic that starts and ends outside the model area are not modelled. Simulated volumes are therefore expected
  to fall below the counts, most outside the peaks and on roads with much freight.

**No feedback from the assignment.**
: The land-use and activity models read fixed skims. Congested travel times of the assignment are not fed back to
  location, destination or mode choice in the validation runs.

## Data

**College students in dormitories.**
: The college location model is estimated on the travel survey, which samples households. Students who live in
  dormitories are not in the sample, so the model describes college students who live in households.

**School inventory of 2023–25.**
: The school inventory (public schools 2024–25, private schools 2023–24, colleges 2023) is used for every simulated
  year from 2016. Schools opened or closed between 2016 and the inventory years are not represented in the earlier
  years.

**Transit ridership after 2020.**
: Mode and transit behaviour are estimated on the 2017/18 travel survey. Transit ridership fell after 2020 and had
  not returned to its earlier level by 2024. The model reproduces the travel behaviour of the survey years on the
  2024 population and service, so simulated boardings are expected to exceed the 2024 ridership counts. Only the
  work-at-home shares of 2024 are imposed.

**Work-at-home is an input.**
: The work-at-home shares by county of the simulated year are taken from the ACS. They are not predicted, and they
  are not a validation measure.

**Cars above three.**
: The land-use model keeps cars as 0, 1, 2 and 3 or more. The number of cars of a household with 3 or more is drawn
  from the ACS distribution by persons aged 16+, not chosen.

## Models

**Workplace choice set.**
: The workplace model is estimated with all zones with jobs in the choice set. In the simulation a job seeker
  chooses among the zones that have a vacant job, so zones with few vacancies are chosen less often than the
  estimated model implies.

**School seats.**
: The school models are estimated without a capacity limit. In the simulation a full K–12 school leaves the choice
  set, so some students attend a school farther away than the model alone would choose.

**Activity frequencies do not respond to travel conditions.**
: Frequencies, start times and durations come from survey distributions. They depend on the day's work or school
  episode, not on travel time or cost.

**Race in residential and school location.**
: The own-race share describes where households and students of each group go. It does not separate preference from
  discrimination, steering or history, and it carries the patterns of 2014–2018 forward.

**Tenure.**
: Owning and renting are not distinguished in the residential location model.

**Correlated distance terms in the stop models.**
: The stop models combine the detour beyond 20 km with the mode-choice logsum, which both grow with the detour
  (variance inflation factors of 12 to 29); the two coefficients should be read together.

**Repeated use of the hold-out half.**
: The hold-out half was consulted more than once in the specification search of several models, so its fit is not a
  fully independent test.
