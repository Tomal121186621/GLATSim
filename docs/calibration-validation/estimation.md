# Estimation

## Common design

- **Sample.** All survey-based models are estimated on the estimation half of the travel survey; residential location
  on ACS PUMS movers; car ownership on ACS PUMS households, with its licence terms on the survey.
- **Weights.** The survey is stratified by home location, which every model except residential location takes as
  given, so these models are estimated without weights. Weights are used only where the sample is selected on the
  outcome: the PUMA level of residential location (whose sample is selected on origin and destination inside the
  zone-system area) and the work tour mode choice (whose sample over-represents rail commuters; weighted exogenous
  sample maximum likelihood).
- **Location probabilities.** A survey location known by traffic zone or tract may cover several model zones; its
  probability is the sum of the probabilities of those zones, weighted by housing units, enrolment or jobs.
- **Choice sets.** School and activity-location models use the full choice set of 1,588 zones; workplace choice the
  chosen zone and 99 sampled zones; the PUMA level of residential location all 97 PUMAs, and the dwelling level 30
  sampled alternatives.
- **Specification search.** Each model is built in blocks of variables from a basic model. A block is kept when its
  likelihood-ratio test is significant at 5 %, it lowers the BIC and its signs are as expected; non-nested forms are
  compared by BIC.
- **Standard errors** are robust (sandwich).
- **Hold-out.** The hold-out half was consulted more than once in the specification search of several models, so its
  fit is not a fully independent test.
- **Software:** Python Biogeme for every model of the estimation package.

## All estimated models

The full results of every model, coefficient by coefficient, are in [Estimated models](estimates/index.md).

\(N\): observations; \(K\): parameters; LL: log-likelihood at the estimates; \(\bar\rho^2\): adjusted rho-square.
Hold-out: log-likelihood per observation on held-out data.

<!-- est:overview -->

| Model (alternatives) | \(N\) | \(K\) | LL | \(\bar\rho^2\) | Hold-out LL per observation |
|---|---:|---:|---:|---:|---:|
| ***Land use and workplace*** | | | | | |
| Residential location: PUMA (97) | 15,163 | 14 | −34,656.7 | 0.500 | −2.296 |
| Residential location: dwelling (30 sampled) | 15,163 | 18 | −47,407.3 | 0.080 | −3.107 |
| Car ownership (4): household terms, ACS | 91,348 | 57 | −79,000.6 | | |
| Car ownership (4): licence terms, survey | 6,550 | 15 | −5,161.2 | | −0.759 |
| Workplace (100 sampled) | 9,707 | 24 | −21,376.5 | 0.521 | −4.811 |
| ***Schools (full choice set)*** | | | | | |
| School location: K–8 (1,144 zones) | 1,509 | 13 | −2,885.6 | 0.721 | −1.953 |
| School location: high school (719 zones) | 668 | 6 | −1,217.0 | 0.722 | −1.810 |
| School location: college (141 zones) | 673 | 9 | −1,810.4 | 0.454 | −2.789 |
| ***DAYMAP: locations*** | | | | | |
| Main activity, four purposes (pooled) (1,588 zones) | 14,341 | 61 | −49,427.5 | 0.532 | −3.370 |
| Stop: shopping (1,588 zones) | 3,979 | 22 | −9,967.0 | 0.659 | −2.526 |
| Stop: recreation (1,588 zones) | 5,064 | 20 | −15,846.5 | 0.575 | −3.201 |
| Stop: accompanying (1,588 zones) | 3,515 | 21 | −12,483.1 | 0.517 | −3.386 |
| Stop: other errands (1,588 zones) | 8,055 | 19 | −24,638.9 | 0.585 | −3.028 |
| Outing from the workplace: first stop (1,588 zones) | 1,180 | 10 | −3,112.3 | 0.663 | −2.707 |
| Work business: usual-workplace workers (1,588 zones) | 1,539 | 17 | −8,442.4 | 0.309 | −5.557 |
| Work business: other persons (1,588 zones) | 1,259 | 16 | −6,819.3 | 0.292 | −5.625 |
| Work trips of home workers (1,588 zones) | 366 | 5 | −1,640.9 | 0.430 | −4.389 |
| School without record; daycare (pooled) (1,588 zones) | 846 | 9 | −3,798.5 | 0.440 | −4.396 |
| ***DAYMAP: tour formation*** | | | | | |
| Outing from the workplace (2) | 8,613 | 7 | −3,069.1 | 0.485 | −0.361 |
| Mode of the outing (2) | 1,177 | 7 | −360.6 | 0.549 | −0.260 |
| Return home (2) | 28,349 | 33 | −13,697.0 | 0.301 | −0.486 |
| ***DAYMAP: modes*** | | | | | |
| Tour mode: work (6) | | | | | with the final runs |
| Tour mode: school (6) | | | | | with the final runs |
| Tour mode: shopping (6) | | | | | with the final runs |
| Tour mode: other (6) | | | | | with the final runs |
| Joint shopping tours | | | | | with the final runs |
| Joint recreation and other tours | | | | | with the final runs |
| Legs of transit tours (5) | | | | | with the final runs |

<!-- /est -->

<p class='estnote'>Residential location, PUMA: weighted by the expected in-area share of origin and destination; inclusive value of the dwelling level with coefficient 1. Workplace: the hold-out is evaluated on the full choice set of 1,587 zones with jobs, the estimation on 100 sampled zones. Car ownership: household and location terms from the ACS, constants and licence terms from the travel survey with the ACS utility fixed up to one scale. Tour and leg mode models: being estimated again with the availability rules of the simulation; their results are posted with the final runs.</p>

The synthetic population (CVAE) is not a likelihood model; its fit is reported in [validation](validation/index.md). The activity
distributions of DAYMAP are 3,946 weighted relative frequencies of the estimation half.

## Linking logsums

Three logsums connect the models:

- **Mode-choice logsum** of a person between two zones for a purpose, from the tour mode model; it enters the stop
  models as the logsum detour. It is computed in estimation exactly as in the simulation, so the stop models are
  estimated again whenever the tour mode models change.
- **Non-work accessibility** of a zone, the destination-choice logsum over all 1,588 zones for shopping, recreation,
  accompanying and other trips, weighted by trip shares (0.329, 0.279, 0.148, 0.243). It enters car ownership as the
  accessibility gained from a car.
- **Inclusive value** of the dwelling level in the PUMA level of residential location.

## Re-estimating the models yourself

Every model can be re-estimated from its data with Python Biogeme; see [the estimation package](../developers/estimation-package.md).
