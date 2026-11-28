# Land use and workplaces

Residential location (two levels: PUMA, then dwelling), car ownership and workplace choice. Residential location is estimated on ACS PUMS movers; car ownership on ACS PUMS households, with its licence terms on the 2017/18 Regional Travel Survey; workplace choice on the estimation half of the survey.

!!! note "Reading the tables"
    Coefficient: maximum-likelihood estimate, with significance stars \*\*\* p < 0.01, \*\* p < 0.05, \* p < 0.10; robust (sandwich) standard error; two-sided p-value. N: observations; K: estimated parameters; LL(β̂): log-likelihood at the estimates; ρ̄²: adjusted rho-square. Hold-out: fit on the held-out half of the data, which was also used in the specification search. "Reference": the omitted category; "—": removed from the model.

### Residential location: PUMA

Upper level: the PUMA a moving household chooses among the 97 PUMAs of the zone-system area. The utility holds the inclusive value of the dwelling level (coefficient fixed at 1), the size of the PUMA's housing market, the distance from the previous home, the commute of the workers, PUMA attributes and the share of the PUMA's households whose householder is of the mover's race category. ACS PUMS movers 2014–2018.

<!-- est:SILO/01_residential_puma -->

<div class="estfit"><span>N = 15,163</span><span>K = 14</span><span>LL(β̂) = −34,656.7</span><span>ρ̄² = 0.500</span><span>Hold-out: LL per mover −2.296</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Size of the PUMA's market*** |  |  |  |
| Ln market size (dwelling stock × fixed PUMA turnover rate) | 0.8447\*\*\* | 0.0324 | <0.001 |
| ***Car time from the previous home (per min)*** |  |  |  |
| Car time 20–60 min from the previous home (min) | −0.0338\*\*\* | 0.0015 | <0.001 |
| Car time over 60 min (min) | −0.0086\*\*\* | 0.0006 | <0.001 |
| ***Staying near the origin*** |  |  |  |
| Destination inside the previous migration area (PUMA group) | 2.5332\*\*\* | 0.0852 | <0.001 |
| Destination bordering the previous migration area | 1.3352\*\*\* | 0.0540 | <0.001 |
| Same state | 1.0805\*\*\* | 0.0347 | <0.001 |
| ***Commute*** |  |  |  |
| Commute, sum over workers of ln(1 + min) | −1.7415\*\*\* | 0.0283 | <0.001 |
| ***PUMA attributes*** |  |  |  |
| Crime index × children | −1.1726\*\*\* | 0.1143 | <0.001 |
| Ln dwelling density | −0.5807\*\*\* | 0.0195 | <0.001 |
| Own-race share of the PUMA's households | 2.0750\*\*\* | 0.0516 | <0.001 |
| Ln dwelling density × single-person household | 0.1709\*\*\* | 0.0230 | <0.001 |
| Ln dwelling density × oldest member under 35 | 0.2485\*\*\* | 0.0217 | <0.001 |
| Ln dwelling density × ln income | −0.1217\*\*\* | 0.0114 | <0.001 |
| Core-city share of the PUMA (DC, Baltimore City) | 0.5129\*\*\* | 0.0401 | <0.001 |

<p class='estnote'>Observations: 15,163; alternatives: 97; parameters: 14. LL(0) = −69,366.3; LL(β̂) = −34,656.7. Hold-out sample: 3,820 movers, LL per mover −2.296 (estimation sample −2.286).</p>

<!-- /est -->

<p class='estnote'>Sample: ACS PUMS movers 2014–2018, weighted by the expected in-area share of origin and destination (mean 1), so LL(β̂) is a weighted log-likelihood; alternatives: all 97 PUMAs, no sampling; the hold-out movers are unweighted. Inclusive value: ln of the mean of exp V of the dwelling level over 200 dwellings drawn at random from the dwellings of the PUMA's recent movers; coefficient fixed at 1. Market size: M<sub>p</sub> = r<sub>p</sub> × dwellings of the PUMA, with the fixed turnover rate r<sub>p</sub> = PUMS dwellings of recent movers × the PUMA's share of housing units in the zone system / 2016 dwellings of the PUMA; in the simulation M<sub>p</sub> changes only with construction and demolition. Car time applies to the part of the move outside the previous migration area and has no effect below 20 min. Previous migration area: share of the dwellings of the household's migration PUMA (ACS) that lie in the PUMA. Commute: peak car time (min) from the PUMA to the jobs of the worker's place-of-work PUMA; transit door-to-door time for households without a car. Own-race share: households whose householder is of the mover's race category (white, Black, Hispanic, other); 2016 in estimation, recomputed every year in the simulation. Income: 2016 dollars, at least \$10,000, ln(income / \$68,500), the median income of the estimation movers; the main density coefficient is that of a household at this income with two or more persons and an oldest member of 35 or older. Core-city share: share of the PUMA's dwellings in the District of Columbia or Baltimore City.</p>

### Residential location: dwelling

Lower level: the dwelling within the chosen PUMA, among the chosen dwelling and 29 drawn at random from the PUMA's dwellings of recent movers. Each term also enters times ln income. ACS PUMS movers 2014–2018.

<!-- est:SILO/02_residential_dwelling -->

<div class="estfit"><span>N = 15,163</span><span>K = 18</span><span>LL(β̂) = −47,407.3</span><span>ρ̄² = 0.080</span><span>Hold-out: LL per mover −3.107</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Affordability*** |  |  |  |
| Affordability: cost above 30 % of income (share) | −6.1428\*\*\* | 0.2078 | <0.001 |
| X ln income | −2.9235\*\*\* | 0.1096 | <0.001 |
| ***Quality*** |  |  |  |
| Quality: ln monthly housing cost | 0.5244\*\*\* | 0.0260 | <0.001 |
| X ln income | 0.3363\*\*\* | 0.0270 | <0.001 |
| ***Size and age of the dwelling*** |  |  |  |
| Bedroom shortfall | −0.7034\*\*\* | 0.0165 | <0.001 |
| X ln income | −0.1527\*\*\* | 0.0182 | <0.001 |
| Bedroom excess | −0.4849\*\*\* | 0.0163 | <0.001 |
| X ln income | 0.1757\*\*\* | 0.0184 | <0.001 |
| Built in the last 5 years | 0.0015 | 0.0335 | 0.964 |
| X ln income | 0.1343\*\*\* | 0.0366 | <0.001 |
| ***Structure type: single-family attached (reference: single-family detached)*** |  |  |  |
| Constant | −0.0205 | 0.0267 | 0.443 |
| X ln income | −0.1653\*\*\* | 0.0319 | <0.001 |
| ***Structure type: multi-family 2–4 units (reference: single-family detached)*** |  |  |  |
| Constant | −0.2426\*\*\* | 0.0431 | <0.001 |
| X ln income | −0.3671\*\*\* | 0.0452 | <0.001 |
| ***Structure type: multi-family 5+ units (reference: single-family detached)*** |  |  |  |
| Constant | −0.1776\*\*\* | 0.0307 | <0.001 |
| X ln income | −0.3208\*\*\* | 0.0360 | <0.001 |
| ***Structure type: mobile home (reference: single-family detached)*** |  |  |  |
| Constant | −0.3796\*\*\* | 0.0836 | <0.001 |
| X ln income | −0.5313\*\*\* | 0.0748 | <0.001 |

<p class='estnote'>Observations: 15,163; alternatives: 30 sampled; parameters: 18. LL(0) = −51,572.4; LL(β̂) = −47,407.3. Hold-out sample: 3,820 movers, LL per mover −3.107 (estimation sample −3.127).</p>

<!-- /est -->

<p class='estnote'>Affordability: the share of income spent on housing above 30 %, max(min(12 × monthly cost / income, 3) − 0.3, 0); 30 % is the cost-burden threshold of the U.S. Department of Housing and Urban Development. Quality: ln monthly housing cost; with the cost burden in the model, the remaining effect of cost is positive and stands for the quality of the dwelling. Income: 2016 dollars, at least \$10,000 in the cost burden and in ln income; ln income = ln(income / \$68,500). Bedroom shortfall and excess: bedrooms needed = household size, at most 5. Structure type: reference single-family detached. Tenure is not modelled.</p>

### Car ownership

Multinomial logit over 0, 1, 2 and 3 or more cars, estimated in two stages. Stage 1 gives the household and location terms from Maryland ACS PUMS households 2014–2018; the ACS does not record driving licences. Stage 2 keeps the stage 1 utility with one scale and adds constants and the licence terms, estimated on the Maryland households of the 2017/18 Regional Travel Survey, which records cars and licences.

<!-- est:SILO/04_car_ownership_rts -->

**Stage 1: household and location terms (ACS PUMS).**

<div class="estfit"><span>N = 91,348</span><span>K = 57</span><span>LL(β̂) = −79,000.6</span></div>

<div class="modetab" markdown>

| Variable | One car | Two cars | Three or more cars |
|---|---:|---:|---:|
| Constant | 2.0133\*\*\*<br><span class='se'>(0.2004)</span> | −0.2603<br><span class='se'>(0.2358)</span> | −2.2926\*\*\*<br><span class='se'>(0.2943)</span> |
| Workers | 0.1003\*\*\*<br><span class='se'>(0.0306)</span> | 0.3195\*\*\*<br><span class='se'>(0.0320)</span> | 0.6133\*\*\*<br><span class='se'>(0.0340)</span> |
| Persons aged 16+: 2 | −0.5959\*\*\*<br><span class='se'>(0.0719)</span> | 2.1008\*\*\*<br><span class='se'>(0.0916)</span> | 1.9841\*\*\*<br><span class='se'>(0.1363)</span> |
| Persons aged 16+: 3 | −1.2292\*\*\*<br><span class='se'>(0.0876)</span> | 1.2304\*\*\*<br><span class='se'>(0.1045)</span> | 2.6242\*\*\*<br><span class='se'>(0.1457)</span> |
| Persons aged 16+: 4 or more | −1.5172\*\*\*<br><span class='se'>(0.1101)</span> | 0.6132\*\*\*<br><span class='se'>(0.1257)</span> | 2.5132\*\*\*<br><span class='se'>(0.1615)</span> |
| Children under 16 | −0.1496\*\*\*<br><span class='se'>(0.0246)</span> | −0.0994\*\*\*<br><span class='se'>(0.0246)</span> | −0.2450\*\*\*<br><span class='se'>(0.0264)</span> |
| Single-person household | −0.3051\*\*\*<br><span class='se'>(0.0721)</span> | −0.0112<br><span class='se'>(0.0936)</span> | −0.2507\*<br><span class='se'>(0.1415)</span> |
| Age of the oldest member ((age − 45) / 10) | −0.0517\*\*\*<br><span class='se'>(0.0132)</span> | −0.1133\*\*\*<br><span class='se'>(0.0153)</span> | 0.0270<br><span class='se'>(0.0190)</span> |
| Age of the oldest member, squared | −0.0361\*\*\*<br><span class='se'>(0.0039)</span> | −0.0486\*\*\*<br><span class='se'>(0.0046)</span> | −0.0989\*\*\*<br><span class='se'>(0.0056)</span> |
| Ln income, slope under \$25k | 0.5187\*\*\*<br><span class='se'>(0.0364)</span> | 0.3750\*\*\*<br><span class='se'>(0.0532)</span> | 0.1436\*<br><span class='se'>(0.0829)</span> |
| Ln income, slope \$25–50k | 1.4976\*\*\*<br><span class='se'>(0.0872)</span> | 2.0586\*\*\*<br><span class='se'>(0.1050)</span> | 2.2350\*\*\*<br><span class='se'>(0.1394)</span> |
| Ln income, slope \$50–100k | 0.4294\*\*\*<br><span class='se'>(0.0997)</span> | 1.3736\*\*\*<br><span class='se'>(0.1038)</span> | 1.6051\*\*\*<br><span class='se'>(0.1138)</span> |
| Ln income, slope above \$100k | −0.2124\*\*<br><span class='se'>(0.1010)</span> | 0.2707\*\*\*<br><span class='se'>(0.1009)</span> | 0.4484\*\*\*<br><span class='se'>(0.1031)</span> |
| Single-family detached dwelling | 0.3260\*\*\*<br><span class='se'>(0.0441)</span> | 0.9475\*\*\*<br><span class='se'>(0.0471)</span> | 1.7522\*\*\*<br><span class='se'>(0.0524)</span> |
| Multi-family dwelling | −0.7812\*\*\*<br><span class='se'>(0.0361)</span> | −1.4651\*\*\*<br><span class='se'>(0.0424)</span> | −1.9741\*\*\*<br><span class='se'>(0.0627)</span> |
| Ln dwelling density of the PUMA (centred) | 0.0006<br><span class='se'>(0.0186)</span> | −0.1276\*\*\*<br><span class='se'>(0.0199)</span> | −0.2820\*\*\*<br><span class='se'>(0.0220)</span> |
| Accessibility gained from a car | 0.6256\*\*\*<br><span class='se'>(0.1297)</span> | 0.9293\*\*\*<br><span class='se'>(0.1531)</span> | 1.5388\*\*\*<br><span class='se'>(0.1825)</span> |
| Ln income × ln density | 0.0548\*\*\*<br><span class='se'>(0.0125)</span> | 0.0157<br><span class='se'>(0.0144)</span> | −0.0447\*\*\*<br><span class='se'>(0.0165)</span> |
| Baltimore City | −0.9056\*\*\*<br><span class='se'>(0.0454)</span> | −1.1589\*\*\*<br><span class='se'>(0.0541)</span> | −1.0500\*\*\*<br><span class='se'>(0.0684)</span> |

</div>

**Stage 2: licence terms (travel survey), stage 1 utility with one scale.**

<div class="estfit"><span>N = 6,550</span><span>K = 15</span><span>LL(β̂) = −5,161.2</span><span>ρ² = 0.356</span><span>Hold-out: LL per household −0.759</span></div>

<div class="modetab" markdown>

| Variable | One car | Two cars | Three or more cars |
|---|---:|---:|---:|
| Constant | 0.9364\*\*\*<br><span class='se'>(0.0953)</span> | 0.5766\*\*\*<br><span class='se'>(0.1017)</span> | 0.8532\*\*\*<br><span class='se'>(0.1273)</span> |
| No licensed person aged 16+ | −3.9789\*\*\*<br><span class='se'>(0.2941)</span> | −3.7364\*\*\*<br><span class='se'>(0.5430)</span> | −3.7364\*\*\*<br><span class='se'>(0.5430)</span> |
| Two licensed persons aged 16+ | 0.7614\*\*\*<br><span class='se'>(0.2499)</span> | 1.6291\*\*\*<br><span class='se'>(0.2602)</span> | 1.2648\*\*\*<br><span class='se'>(0.2759)</span> |
| Three or more licensed persons aged 16+ | 0.3868<br><span class='se'>(0.7595)</span> | 2.2179\*\*\*<br><span class='se'>(0.7268)</span> | 2.7989\*\*\*<br><span class='se'>(0.7297)</span> |
| Persons aged 16+ without a licence | 0.0507<br><span class='se'>(0.1116)</span> | −0.4550\*\*\*<br><span class='se'>(0.1303)</span> | −1.1609\*\*\*<br><span class='se'>(0.1530)</span> |

</div>

<p class='estnote'>Cells: coefficient (robust standard error); no car is the reference alternative. Stage 2: scale of the stage 1 utility μ = 0.833 (0.028); households without a licensed person have one coefficient for two and for three or more cars. LL with constants only = −8,010.7; LL with the stage 1 model alone = −5,623.8; hold-out half (6,552 households): LL = −4,972.5.</p>

<!-- /est -->

<p class='estnote'>Stage 1: unweighted multinomial logit on the ACS estimation sample (80 %); income in 2016 dollars, ln(income / \$50k), at least \$5k, piecewise linear with bends at \$25k, \$50k and \$100k; density centred at its mean; persons aged 16+: reference 0 or 1; dwelling type: reference single-family attached and other; the accessibility gain is that of the household's income group. Bedrooms are not in the model because the survey does not record them. Stage 2: unweighted, estimation half of the survey with the other half as hold-out; licensed persons aged 16+: reference one. The survey has fewer households without a car than the ACS, so in the simulation the three constants are shifted to the ACS car shares of the 2016 base population, with one shift for Maryland, one for the District of Columbia and one for the other states ([Calibration](../calibration.md)).</p>

### Workplace choice

Choice of the workplace zone, with the chosen zone and 99 zones drawn at random from the 1,587 zones with jobs; 24 parameters. Survey estimation half.

<div class="estfit"><span>N = 9,707</span><span>K = 24</span><span>LL(β̂) = −21,376.5</span><span>ρ̄² = 0.521</span><span>Hold-out: LL per worker −4.811 (all zones)</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Size*** |  |  |  |
| Size coefficient μ (ln of total jobs) | 0.8369\*\*\* | 0.0122 | <0.001 |
| ***Car time*** |  |  |  |
| Time (min) | −0.0701\*\*\* | 0.0031 | <0.001 |
| Ln(1+time) | −0.4756\*\*\* | 0.1015 | <0.001 |
| ***Car time × person*** |  |  |  |
| Time × woman | −0.0158\*\*\* | 0.0017 | <0.001 |
| Time × age 30–54 | reference |  |  |
| Time × age <30 | −0.0164\*\*\* | 0.0029 | <0.001 |
| Time × age 55+ | −0.0057\*\*\* | 0.0020 | 0.004 |
| Time × income \$35–75k | reference |  |  |
| Time × income <\$35k | −0.0179\*\*\* | 0.0055 | 0.001 |
| Time × income \$75–150k | 0.0068\*\*\* | 0.0024 | 0.005 |
| Time × income \$150k+ | 0.0107\*\*\* | 0.0026 | <0.001 |
| Time × driving licence | 0.0236\*\*\* | 0.0072 | 0.001 |
| Time × household size | −0.0018\*\* | 0.0007 | 0.012 |
| Time × rural home zone | 0.0058\*\*\* | 0.0018 | 0.002 |
| Time × household without a car | −0.0203\*\*\* | 0.0074 | 0.006 |
| ***Borders and the District*** |  |  |  |
| Same zone | 0.6814\*\*\* | 0.0865 | <0.001 |
| Other county | −0.2653\*\*\* | 0.0368 | <0.001 |
| Other state | −0.6772\*\*\* | 0.0496 | <0.001 |
| DC workplace, home outside DC | 0.8340\*\*\* | 0.0531 | <0.001 |
| ***Job mix × person*** |  |  |  |
| Office share × income \$35k or more | reference |  |  |
| Office share × income <\$35k | −0.7702\*\*\* | 0.2432 | 0.002 |
| Retail share × age <30 | 1.5432\*\*\* | 0.1977 | <0.001 |
| Industrial share × woman | −1.4910\*\*\* | 0.1285 | <0.001 |
| ***Wage proxy*** |  |  |  |
| High-wage share | 1.5238\*\*\* | 0.1751 | <0.001 |
| High-wage share × income \$35–75k | reference |  |  |
| High-wage share × income <\$35k | −0.8870\*\* | 0.3839 | 0.021 |
| High-wage share × income \$75–150k | 1.1052\*\*\* | 0.2005 | <0.001 |
| High-wage share × income \$150k+ | 1.7629\*\*\* | 0.2076 | <0.001 |

<p class='estnote'>Observations: 9,707 workers; alternatives: chosen zone + 99 zones sampled uniformly from the 1,587 zones with jobs (no correction needed); parameters: 24. LL(0) = −44,702.4; LL(β̂) = −21,376.5; ρ² = 0.522; AIC = 42,801.1; BIC = 42,973.4. Hold-out half (9,749 workers, all 1,587 zones; also used in the specification search): LL = −46,905.5 (−4.811 per worker). Estimation: maximum likelihood with analytic gradient; robust (sandwich) standard errors. Dependent variable: zone of the usual workplace of workers with a fixed workplace outside their home (estimation half of the Regional Travel Survey 2017/18). Size term μln S<sub>j</sub>, S<sub>j</sub> = total jobs of the zone (the four job types weighted equally). Income groups: the classes of the survey (under \$35k, \$35–75k, \$75–150k, \$150k or more, in survey dollars); reference \$35–75k. Car time: peak car time home–workplace (min). Shares: job shares of the workplace zone; high-wage share: share of high-earning jobs. Person variables in the time interactions are centred at their estimation-half means, so the time coefficient is the effect for the mean worker.</p>

![Workplace choice: estimates with 95 % robust intervals.](../../assets/img/estimates/fig_workplace_coef.png)
<p class="estnote">Workplace choice: estimates with 95 % robust intervals.</p>

![Workplace choice: workplaces of the hold-out workers by PUMA, observed and model, and model minus observed.](../../assets/img/estimates/fig_workplace_holdout_map.png)
<p class="estnote">Workplace choice: workplaces of the hold-out workers by PUMA, observed and model, and model minus observed.</p>
