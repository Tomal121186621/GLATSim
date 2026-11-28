# Destinations and stops

Location models of DAYMAP (Daily Activity Model for Agent Plans) over the full choice set of 1,588 zones, estimated on the survey estimation half. Each model has one attraction variable, entered as its own log term, β ln(1 + x), and ln zone area where a density term would otherwise be needed. The four stop models read the logsum of the tour mode models and are estimated again whenever those models change.

!!! note "Reading the tables"
    Coefficient: maximum-likelihood estimate, with significance stars \*\*\* p < 0.01, \*\* p < 0.05, \* p < 0.10; robust (sandwich) standard error; two-sided p-value. N: observations; K: estimated parameters; LL(β̂): log-likelihood at the estimates; ρ̄²: adjusted rho-square. Hold-out: fit on the held-out half of the data, which was also used in the specification search. "Reference": the omitted category; "—": removed from the model.

### Main destination of discretionary tours

One logit for shopping, recreation, accompanying and other errands, from home, with a scale for each purpose. Level of service: piecewise car distance and car generalised time.

<!-- est:DAYMAP/01_primary_destination_pooled -->

<div class="estfit"><span>N = 14,341</span><span>K = 61</span><span>LL(β̂) = −49,427.5</span><span>ρ̄² = 0.532</span><span>Hold-out: LL per record −3.370</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***All purposes: distance and impedance*** |  |  |  |
| Distance 0–1 km (per km) | −3.8633\*\*\* | 0.2474 | <0.001 |
| Distance 1–2 km | −1.0004\*\*\* | 0.0763 | <0.001 |
| Distance 2–5 km | −0.5475\*\*\* | 0.0215 | <0.001 |
| Distance 5–10 km | −0.2281\*\*\* | 0.0106 | <0.001 |
| Distance 10–20 km | −0.1539\*\*\* | 0.0057 | <0.001 |
| Distance 20–50 km | −0.0828\*\*\* | 0.0043 | <0.001 |
| ***All purposes: boundaries*** |  |  |  |
| Outside the origin county | −0.5355\*\*\* | 0.0363 | <0.001 |
| Outside the origin state | −0.6317\*\*\* | 0.0611 | <0.001 |
| ***All purposes: interactions with ln(distance)*** |  |  |  |
| Ln(distance) × no car | −0.3730\*\*\* | 0.0533 | <0.001 |
| Ln(distance) × cars < drivers | −0.1526\*\*\* | 0.0321 | <0.001 |
| Ln(distance) × worker | −0.0525\* | 0.0277 | 0.058 |
| Ln(distance) × person < 18 | −0.0026 | 0.0404 | 0.948 |
| Ln(distance) × person 65+ | −0.0748\*\* | 0.0298 | 0.012 |
| Ln(distance) × household with children | −0.2069\*\*\* | 0.0295 | <0.001 |
| Ln(distance) × male | −0.0071 | 0.0219 | 0.746 |
| Ln(distance) × one-person household | −0.0822\*\* | 0.0320 | 0.010 |
| Ln(distance) × AM 6–9 | −0.2476\*\*\* | 0.0392 | <0.001 |
| Ln(distance) × PM 15–19 | −0.1182\*\*\* | 0.0263 | <0.001 |
| Ln(distance) × evening 19–6 | −0.0011 | 0.0348 | 0.975 |
| Ln(distance) × tour with at least one stop | 0.4577\*\*\* | 0.0257 | <0.001 |
| ***Shopping: same zone*** |  |  |  |
| Intrazonal (destination = home zone) | −1.0336\*\*\* | 0.0604 | <0.001 |
| ***Shopping: area*** |  |  |  |
| Baltimore City | −1.0854\*\*\* | 0.1177 | <0.001 |
| Washington DC | 0.0738 | 0.1471 | 0.616 |
| High job-density zone | −0.6292\*\*\* | 0.0911 | <0.001 |
| Virginia | 0.2942\*\*\* | 0.1027 | 0.004 |
| Delaware, Pennsylvania, West Virginia | 1.2439\*\*\* | 0.1729 | <0.001 |
| ***Shopping: land use*** |  |  |  |
| Ln(zone area, km²) | 0.2463\*\*\* | 0.0260 | <0.001 |
| Land-use mix (entropy) | −0.0247 | 0.1154 | 0.831 |
| ***Shopping: attraction*** |  |  |  |
| Ln(1 + retail jobs) | 1.0497\*\*\* | 0.0216 | <0.001 |
| ***Recreation: same zone*** |  |  |  |
| Intrazonal (destination = home zone) | −0.5870\*\*\* | 0.0714 | <0.001 |
| ***Recreation: area*** |  |  |  |
| Baltimore City | −0.1146 | 0.1446 | 0.428 |
| Washington DC | 0.9139\*\*\* | 0.1412 | <0.001 |
| High job-density zone | 0.6411\*\*\* | 0.0983 | <0.001 |
| Virginia | 0.5959\*\*\* | 0.1084 | <0.001 |
| Delaware, Pennsylvania, West Virginia | 0.2485 | 0.2322 | 0.284 |
| ***Recreation: land use*** |  |  |  |
| Ln(zone area, km²) | 0.4519\*\*\* | 0.0288 | <0.001 |
| Land-use mix (entropy) | 0.7290\*\*\* | 0.1350 | <0.001 |
| ***Recreation: distance and impedance*** |  |  |  |
| Car generalised time (min) | −0.0275\*\*\* | 0.0025 | <0.001 |
| ***Recreation: attraction*** |  |  |  |
| Ln(1 + retail jobs) | 0.4880\*\*\* | 0.0253 | <0.001 |
| ***Recreation: scale*** |  |  |  |
| Scale μ (p against 1) | 0.8253\*\*\* | 0.0204 | <0.001 |
| ***Accompanying: same zone*** |  |  |  |
| Intrazonal (destination = home zone) | −0.2922\*\*\* | 0.1123 | 0.009 |
| ***Accompanying: area*** |  |  |  |
| Baltimore City | −0.3442 | 0.2652 | 0.194 |
| Washington DC | 0.7994\*\*\* | 0.2186 | <0.001 |
| High job-density zone | 1.1662\*\*\* | 0.1963 | <0.001 |
| Virginia | 0.8176\*\*\* | 0.2476 | <0.001 |
| ***Accompanying: land use*** |  |  |  |
| Ln(zone area, km²) | 0.3982\*\*\* | 0.0563 | <0.001 |
| Land-use mix (entropy) | 1.2160\*\*\* | 0.1990 | <0.001 |
| ***Accompanying: distance and impedance*** |  |  |  |
| Car generalised time (min) | −0.0534\*\*\* | 0.0090 | <0.001 |
| ***Accompanying: attraction*** |  |  |  |
| Ln(1 + school enrolment) | 0.1858\*\*\* | 0.0208 | <0.001 |
| ***Accompanying: scale*** |  |  |  |
| Scale μ (p against 1) | 0.8202\*\*\* | 0.0366 | <0.001 |
| ***Other: same zone*** |  |  |  |
| Intrazonal (destination = home zone) | −0.6038\*\*\* | 0.0835 | <0.001 |
| ***Other: area*** |  |  |  |
| Baltimore City | 0.1180 | 0.1564 | 0.450 |
| Washington DC | 0.5633\*\*\* | 0.1465 | <0.001 |
| High job-density zone | 0.5054\*\*\* | 0.1203 | <0.001 |
| Virginia | 0.9774\*\*\* | 0.1136 | <0.001 |
| Delaware, Pennsylvania, West Virginia | 0.4921\* | 0.2584 | 0.057 |
| ***Other: land use*** |  |  |  |
| Ln(zone area, km²) | 0.3014\*\*\* | 0.0325 | <0.001 |
| Land-use mix (entropy) | 0.3603\*\* | 0.1571 | 0.022 |
| ***Other: attraction*** |  |  |  |
| Ln(1 + retail jobs) | 0.5221\*\*\* | 0.0265 | <0.001 |
| ***Other: scale*** |  |  |  |
| Scale μ (p against 1) | 0.7449\*\*\* | 0.0114 | <0.001 |
| ***Shopping and other: distance and impedance*** |  |  |  |
| Car generalised time (min) | −0.0390\*\*\* | 0.0023 | <0.001 |

<p class='estnote'>Observations: 14,341; alternatives: 1,588 zones; parameters: 61. LL(0) = −105,696.5; LL(β̂) = −49,427.5. Hold-out sample: 14,177 records, LL per record −3.370 (estimation sample −3.447).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted; estimation half of the Regional Travel Survey. Locations: the survey's traffic zones, spread over the model zones by housing units (home ends) or jobs (activity ends); the likelihood is averaged over the possible zones of the destination and of home (location mixture). Attraction: β_pln(1+x<sub>pj</sub>), x<sub>pj</sub> the retail jobs of zone j (school enrolment for accompanying). Zone area in km², at least 0.05 km². Distance: car distance from home (km), piecewise linear with the slope per km in each band; ln(distance) interactions with person, household, arrival-time and tour flags; high job-density zone: at least 10,000 jobs per km²; land-use mix: entropy of the job and population shares (0–1); car generalised time: car time plus cost over the household's value of time (min).</p>

### Stop location: shopping

Location of an intermediate shopping stop by its detour between the previous location and the next anchor, with the logsum of the tour mode models over the detour.

<!-- est:DAYMAP/02_stop_shopping -->

<div class="estfit"><span>N = 3,979</span><span>K = 22</span><span>LL(β̂) = −9,967.0</span><span>ρ̄² = 0.659</span><span>Hold-out: LL per record −2.526</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Detour and impedance*** |  |  |  |
| Detour 1–2 km | −0.4961\*\*\* | 0.0778 | <0.001 |
| Detour 2–5 km | −0.2110\*\*\* | 0.0330 | <0.001 |
| Detour 5–10 km | −0.1440\*\*\* | 0.0208 | <0.001 |
| Detour 10–20 km | −0.1591\*\*\* | 0.0143 | <0.001 |
| Detour > 20 km | −0.0412\*\*\* | 0.0069 | <0.001 |
| Mode-choice logsum, detour | 0.6405\*\*\* | 0.0712 | <0.001 |
| ***Anchor zones*** |  |  |  |
| Stop in the zone of the previous location | 0.3139\*\*\* | 0.0575 | <0.001 |
| Stop in the zone of the next anchor | 0.2684\*\*\* | 0.0607 | <0.001 |
| ***Area*** |  |  |  |
| Baltimore City | −0.8258\*\*\* | 0.1661 | <0.001 |
| Washington DC | −0.3634\*\* | 0.1449 | 0.012 |
| High job-density zone | −0.3114\*\*\* | 0.1007 | 0.002 |
| Virginia | 0.1724 | 0.1510 | 0.254 |
| Delaware, Pennsylvania, West Virginia | 0.7364 | 0.5004 | 0.141 |
| ***Land use*** |  |  |  |
| Ln(zone area, km²) | 0.3889\*\*\* | 0.0336 | <0.001 |
| Land-use mix (entropy) | −0.5161\*\*\* | 0.1375 | <0.001 |
| ***Boundaries*** |  |  |  |
| Outside the counties of both anchors | −0.7368\*\*\* | 0.0895 | <0.001 |
| Outside the states of both anchors | −0.5730\*\*\* | 0.1912 | 0.003 |
| ***Interactions with ln(1 + detour)*** |  |  |  |
| Ln(1 + detour) × no car | 0.0299 | 0.1453 | 0.837 |
| Ln(1 + detour) × cars < drivers | −0.2300\*\*\* | 0.0677 | 0.001 |
| Ln(1 + detour) × household size (persons) | 0.0483\*\*\* | 0.0167 | 0.004 |
| Ln(1 + detour) × tour mode not car | −0.5322\*\*\* | 0.0918 | <0.001 |
| ***Attraction*** |  |  |  |
| Ln(1 + retail jobs) | 0.9156\*\*\* | 0.0260 | <0.001 |

<p class='estnote'>Observations: 3,979; alternatives: 1,588 zones; parameters: 22. LL(0) = −29,326.1; LL(β̂) = −9,967.0. Hold-out sample: 3,846 records, LL per record −2.526 (estimation sample −2.505).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted; estimation half of the Regional Travel Survey. Locations: the survey's traffic zones, spread over the model zones by housing units (home ends) or jobs (activity ends); the likelihood is averaged over the possible zones of the destination and of the anchors (location mixture). Attraction: βln(1+x<sub>j</sub>), x<sub>j</sub> the retail jobs of zone j. Zone area in km², at least 0.05 km². Dependent variable: chosen zone of the stop. Detour: d(a,j) + d(j,b) - d(a,b) by car (km) between the origin a of the trip to the stop and the next anchor b of the tour (the primary destination for an outbound stop, home for an inbound stop), piecewise linear with the slope per km in each band; interactions with person, household, tour and arrival-time flags; land-use mix: entropy of the job and population shares (0–1); logsum: mode-choice logsum of the detour; transit available: bus door-to-door time below 120 min.</p>

### Stop location: recreation

Location of an intermediate recreation stop.

<!-- est:DAYMAP/03_stop_recreation -->

<div class="estfit"><span>N = 5,064</span><span>K = 20</span><span>LL(β̂) = −15,846.5</span><span>ρ̄² = 0.575</span><span>Hold-out: LL per record −3.201</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Detour and impedance*** |  |  |  |
| Detour 1–2 km | −0.4944\*\*\* | 0.0673 | <0.001 |
| Detour 2–5 km | −0.1343\*\*\* | 0.0280 | <0.001 |
| Detour 5–10 km | −0.0709\*\*\* | 0.0176 | <0.001 |
| Detour 10–20 km | −0.1399\*\*\* | 0.0098 | <0.001 |
| Detour > 20 km | −0.0214\*\*\* | 0.0031 | <0.001 |
| Mode-choice logsum, detour | 1.2335\*\*\* | 0.0726 | <0.001 |
| ***Anchor zones*** |  |  |  |
| Stop in the zone of the previous location | 0.4396\*\*\* | 0.0541 | <0.001 |
| Stop in the zone of the next anchor | 0.2715\*\*\* | 0.0560 | <0.001 |
| ***Area*** |  |  |  |
| Baltimore City | −0.2471\*\* | 0.1104 | 0.025 |
| Washington DC | 0.4804\*\*\* | 0.1022 | <0.001 |
| High job-density zone | 0.6760\*\*\* | 0.0657 | <0.001 |
| Virginia | 0.2045\* | 0.1082 | 0.059 |
| Delaware, Pennsylvania, West Virginia | 0.9043\*\*\* | 0.2275 | <0.001 |
| ***Land use*** |  |  |  |
| Ln(zone area, km²) | 0.4587\*\*\* | 0.0253 | <0.001 |
| Land-use mix (entropy) | 0.0012 | 0.1077 | 0.991 |
| ***Boundaries*** |  |  |  |
| Outside the counties of both anchors | −0.8315\*\*\* | 0.0697 | <0.001 |
| Outside the states of both anchors | −0.4174\*\*\* | 0.1236 | 0.001 |
| ***Interactions with ln(1 + detour)*** |  |  |  |
| Ln(1 + detour) × tour mode not car | −0.3212\*\*\* | 0.0502 | <0.001 |
| Ln(1 + detour) × inbound stop | 0.1302\*\*\* | 0.0300 | <0.001 |
| ***Attraction*** |  |  |  |
| Ln(1 + retail jobs) | 0.4536\*\*\* | 0.0190 | <0.001 |

<p class='estnote'>Observations: 5,064; alternatives: 1,588 zones; parameters: 20. LL(0) = −37,322.8; LL(β̂) = −15,846.5. Hold-out sample: 5,184 records, LL per record −3.201 (estimation sample −3.129).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted; estimation half of the Regional Travel Survey. Locations: the survey's traffic zones, spread over the model zones by housing units (home ends) or jobs (activity ends); the likelihood is averaged over the possible zones of the destination and of the anchors (location mixture). Attraction: βln(1+x<sub>j</sub>), x<sub>j</sub> the retail jobs of zone j. Zone area in km², at least 0.05 km². Dependent variable: chosen zone of the stop. Detour: d(a,j) + d(j,b) - d(a,b) by car (km) between the origin a of the trip to the stop and the next anchor b of the tour (the primary destination for an outbound stop, home for an inbound stop), piecewise linear with the slope per km in each band; interactions with person, household, tour and arrival-time flags; land-use mix: entropy of the job and population shares (0–1); logsum: mode-choice logsum of the detour; transit available: bus door-to-door time below 120 min.</p>

### Stop location: accompanying

Location of an intermediate drop-off or pick-up stop.

<!-- est:DAYMAP/04_stop_accompanying -->

<div class="estfit"><span>N = 3,515</span><span>K = 21</span><span>LL(β̂) = −12,483.1</span><span>ρ̄² = 0.517</span><span>Hold-out: LL per record −3.386</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Detour and impedance*** |  |  |  |
| Detour 1–2 km | −0.0868 | 0.0784 | 0.268 |
| Detour 2–5 km | −0.1738\*\*\* | 0.0312 | <0.001 |
| Detour 5–10 km | −0.0722\*\*\* | 0.0182 | <0.001 |
| Detour 10–20 km | −0.1172\*\*\* | 0.0102 | <0.001 |
| Detour > 20 km | −0.0404\*\*\* | 0.0043 | <0.001 |
| Mode-choice logsum, detour | 1.1150\*\*\* | 0.1287 | <0.001 |
| ***Anchor zones*** |  |  |  |
| Stop in the zone of the previous location | 0.5651\*\*\* | 0.0687 | <0.001 |
| Stop in the zone of the next anchor | 0.3033\*\*\* | 0.0718 | <0.001 |
| ***Area*** |  |  |  |
| Baltimore City | −0.2666\*\* | 0.1322 | 0.044 |
| Washington DC | −0.2055\* | 0.1128 | 0.068 |
| High job-density zone | 0.9102\*\*\* | 0.0921 | <0.001 |
| Virginia | 0.3044\*\*\* | 0.1137 | 0.007 |
| Delaware, Pennsylvania, West Virginia | −0.1403 | 0.4334 | 0.746 |
| ***Land use*** |  |  |  |
| Ln(zone area, km²) | 0.5371\*\*\* | 0.0289 | <0.001 |
| Land-use mix (entropy) | 0.6100\*\*\* | 0.1016 | <0.001 |
| ***Boundaries*** |  |  |  |
| Outside the counties of both anchors | −1.0014\*\*\* | 0.0793 | <0.001 |
| Outside the states of both anchors | −0.1241 | 0.1353 | 0.359 |
| ***Interactions with ln(1 + detour)*** |  |  |  |
| Ln(1 + detour) × no car | 0.1821 | 0.2707 | 0.501 |
| Ln(1 + detour) × cars < drivers | −0.0777 | 0.0483 | 0.108 |
| Ln(1 + detour) × tour mode not car | −0.2838\*\*\* | 0.0677 | <0.001 |
| ***Attraction*** |  |  |  |
| Ln(1 + school enrolment) | 0.1117\*\*\* | 0.0088 | <0.001 |

<p class='estnote'>Observations: 3,515; alternatives: 1,588 zones; parameters: 21. LL(0) = −25,906.4; LL(β̂) = −12,483.1. Hold-out sample: 3,554 records, LL per record −3.386 (estimation sample −3.551).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted; estimation half of the Regional Travel Survey. Locations: the survey's traffic zones, spread over the model zones by housing units (home ends) or jobs (activity ends); the likelihood is averaged over the possible zones of the destination and of the anchors (location mixture). Attraction: βln(1+x<sub>j</sub>), x<sub>j</sub> the school enrolment of zone j. Zone area in km², at least 0.05 km². Dependent variable: chosen zone of the stop. Detour: d(a,j) + d(j,b) - d(a,b) by car (km) between the origin a of the trip to the stop and the next anchor b of the tour (the primary destination for an outbound stop, home for an inbound stop), piecewise linear with the slope per km in each band; interactions with person, household, tour and arrival-time flags; land-use mix: entropy of the job and population shares (0–1); logsum: mode-choice logsum of the detour; transit available: bus door-to-door time below 120 min.</p>

### Stop location: other errands

Location of an intermediate stop for other errands.

<!-- est:DAYMAP/05_stop_other -->

<div class="estfit"><span>N = 8,055</span><span>K = 19</span><span>LL(β̂) = −24,638.9</span><span>ρ̄² = 0.585</span><span>Hold-out: LL per record −3.028</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Detour and impedance*** |  |  |  |
| Detour 1–2 km | −0.3875\*\*\* | 0.0514 | <0.001 |
| Detour 2–5 km | −0.2036\*\*\* | 0.0221 | <0.001 |
| Detour 5–10 km | −0.0644\*\*\* | 0.0135 | <0.001 |
| Detour 10–20 km | −0.1414\*\*\* | 0.0077 | <0.001 |
| Detour > 20 km | −0.0170\*\*\* | 0.0029 | <0.001 |
| Mode-choice logsum, detour | 1.4307\*\*\* | 0.0843 | <0.001 |
| ***Anchor zones*** |  |  |  |
| Stop in the zone of the previous location | 0.5420\*\*\* | 0.0404 | <0.001 |
| Stop in the zone of the next anchor | 0.1970\*\*\* | 0.0423 | <0.001 |
| ***Area*** |  |  |  |
| Baltimore City | −0.1990\*\* | 0.0860 | 0.021 |
| Washington DC | −0.0783 | 0.0861 | 0.363 |
| High job-density zone | 0.3640\*\*\* | 0.0554 | <0.001 |
| Virginia | 0.2111\*\* | 0.0917 | 0.021 |
| Delaware, Pennsylvania, West Virginia | −0.2807 | 0.2364 | 0.235 |
| ***Land use*** |  |  |  |
| Ln(zone area, km²) | 0.3939\*\*\* | 0.0203 | <0.001 |
| Land-use mix (entropy) | 0.2662\*\*\* | 0.0875 | 0.002 |
| ***Boundaries*** |  |  |  |
| Outside the counties of both anchors | −1.0161\*\*\* | 0.0589 | <0.001 |
| Outside the states of both anchors | −0.1929\* | 0.1014 | 0.057 |
| ***Interactions with ln(1 + detour)*** |  |  |  |
| Ln(1 + detour) × tour mode not car | −0.3152\*\*\* | 0.0473 | <0.001 |
| ***Attraction*** |  |  |  |
| Ln(1 + retail jobs) | 0.4707\*\*\* | 0.0145 | <0.001 |

<p class='estnote'>Observations: 8,055; alternatives: 1,588 zones; parameters: 19. LL(0) = −59,367.2; LL(β̂) = −24,638.9. Hold-out sample: 8,010 records, LL per record −3.028 (estimation sample −3.059).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted; estimation half of the Regional Travel Survey. Locations: the survey's traffic zones, spread over the model zones by housing units (home ends) or jobs (activity ends); the likelihood is averaged over the possible zones of the destination and of the anchors (location mixture). Attraction: βln(1+x<sub>j</sub>), x<sub>j</sub> the retail jobs of zone j. Zone area in km², at least 0.05 km². Dependent variable: chosen zone of the stop. Detour: d(a,j) + d(j,b) - d(a,b) by car (km) between the origin a of the trip to the stop and the next anchor b of the tour (the primary destination for an outbound stop, home for an inbound stop), piecewise linear with the slope per km in each band; interactions with person, household, tour and arrival-time flags; land-use mix: entropy of the job and population shares (0–1); logsum: mode-choice logsum of the detour; transit available: bus door-to-door time below 120 min.</p>

### Outing from the workplace: first stop

Location of the first stop of an outing that starts and ends at the workplace.

<!-- est:DAYMAP/06_outing_first_stop_destination -->

<div class="estfit"><span>N = 1,180</span><span>K = 10</span><span>LL(β̂) = −3,112.3</span><span>ρ̄² = 0.663</span><span>Hold-out: LL per record −2.707</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Distance and impedance*** |  |  |  |
| Distance 0–1 km (per km) | −5.9496\*\*\* | 0.4628 | <0.001 |
| Distance 1–2 km | −1.2190\*\*\* | 0.2130 | <0.001 |
| Distance 2–5 km | −0.3562\*\*\* | 0.0810 | <0.001 |
| Distance 5–10 km | −0.3237\*\*\* | 0.0484 | <0.001 |
| Distance 10–20 km | −0.1093\*\*\* | 0.0384 | 0.004 |
| Distance 20–50 km | −0.0505\* | 0.0304 | 0.096 |
| Car generalised time (min) | −0.0691\*\*\* | 0.0239 | 0.004 |
| ***Same zone*** |  |  |  |
| Intrazonal (destination = workplace zone) | −0.2151 | 0.1564 | 0.169 |
| ***Boundaries*** |  |  |  |
| Outside the workplace county | −1.3915\*\*\* | 0.1828 | <0.001 |
| ***Attraction*** |  |  |  |
| Ln(1 + retail jobs) | 0.6934\*\*\* | 0.0476 | <0.001 |

<p class='estnote'>Observations: 1,180; alternatives: 1,588 zones; parameters: 10. LL(0) = −9,260.1; LL(β̂) = −3,112.3. Hold-out sample: 1,155 records, LL per record −2.707 (estimation sample −2.638).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted. Destinations: the survey's census tract, matched to the model zones by the area of their overlap. Estimation half of the Regional Travel Survey. Attraction: βln(1+x<sub>j</sub>), x<sub>j</sub> the retail jobs of zone j. Same form and estimator as the other location models with the usual workplace as the anchor: distance from the workplace (km), piecewise linear with the slope per km in each band.</p>

![Outing first stops: hold-out records by PUMA, observed and model, and model minus observed.](../../assets/img/estimates/fig_daymap_outing_dest_holdout_map.png)
<p class="estnote">Outing first stops: hold-out records by PUMA, observed and model, and model minus observed.</p>

### Work business: workers with a usual workplace

Location of work-business episodes, with home and workplace as anchors.

<!-- est:DAYMAP/07_work_business_usual_workplace -->

<div class="estfit"><span>N = 1,539</span><span>K = 17</span><span>LL(β̂) = −8,442.4</span><span>ρ̄² = 0.309</span><span>Hold-out: LL per record −5.557</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Detour and impedance*** |  |  |  |
| Detour 1–2 km | −0.2592\* | 0.1445 | 0.073 |
| Detour 2–5 km | −0.1235\*\* | 0.0603 | 0.040 |
| Detour 5–10 km | −0.0088 | 0.0318 | 0.782 |
| Detour 10–20 km | −0.0736\*\*\* | 0.0132 | <0.001 |
| Detour > 20 km | −0.0185\*\*\* | 0.0047 | <0.001 |
| Car generalised time, detour (min) | −0.0080\* | 0.0042 | 0.056 |
| ***Same zone*** |  |  |  |
| Stop in the home zone | 1.2362\*\*\* | 0.1254 | <0.001 |
| Stop in the workplace zone | −0.4833\*\*\* | 0.1704 | 0.005 |
| ***Land use*** |  |  |  |
| Ln(zone area, km²) | 0.1628\*\*\* | 0.0289 | <0.001 |
| Land-use mix (entropy) | 0.3179 | 0.1947 | 0.103 |
| ***Boundaries*** |  |  |  |
| Outside the counties of both anchors | −1.0087\*\*\* | 0.0819 | <0.001 |
| ***Interactions with ln(1 + detour)*** |  |  |  |
| Ln(1 + detour) × no car | −0.1606 | 0.1164 | 0.168 |
| Ln(1 + detour) × cars < drivers | −0.2771\*\*\* | 0.0696 | <0.001 |
| Ln(1 + detour) × AM 6–9 | 0.0531 | 0.0517 | 0.305 |
| Ln(1 + detour) × PM 15–19 | −0.2295\*\*\* | 0.0568 | <0.001 |
| Ln(1 + detour) × evening 19–6 | −0.2192\*\* | 0.0972 | 0.024 |
| ***Attraction*** |  |  |  |
| Ln(1 + office jobs) | 0.5558\*\*\* | 0.0250 | <0.001 |

<p class='estnote'>Observations: 1,539; alternatives: 1,588 zones; parameters: 17. LL(0) = −12,240.8; LL(β̂) = −8,442.4. Hold-out sample: 1,529 records, LL per record −5.557 (estimation sample −5.486).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted. Destinations: the survey's census tract, matched to the model zones by the area of their overlap. Estimation half of the Regional Travel Survey. Attraction: βln(1+x<sub>j</sub>), x<sub>j</sub> the office jobs of zone j. Zone area in km², at least 0.05 km². Detour: d(h,j) + d(j,w) - d(h,w) by car between home h and the usual workplace w (km), piecewise linear with the slope per km in each band; interactions with household and arrival-time flags; land-use mix: entropy of the job and population shares (0–1); logsum: mode-choice logsum of the stop.</p>

### Work business: other persons

Location of work-business episodes of persons without a usual workplace.

<!-- est:DAYMAP/08_work_business_other_persons -->

<div class="estfit"><span>N = 1,259</span><span>K = 16</span><span>LL(β̂) = −6,819.3</span><span>ρ̄² = 0.292</span><span>Hold-out: LL per record −5.625</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Distance and impedance*** |  |  |  |
| Distance 1–2 km | −2.1253\*\*\* | 0.2528 | <0.001 |
| Distance 2–5 km | −0.1183 | 0.0814 | 0.146 |
| Distance 5–10 km | −0.1706\*\*\* | 0.0325 | <0.001 |
| Distance 10–20 km | −0.1145\*\*\* | 0.0138 | <0.001 |
| Distance 20–50 km | −0.0811\*\*\* | 0.0054 | <0.001 |
| Distance > 50 km | −0.0392\*\*\* | 0.0033 | <0.001 |
| ***Same zone*** |  |  |  |
| Intrazonal (destination = home zone) | 0.7504\*\*\* | 0.1792 | <0.001 |
| ***Area*** |  |  |  |
| Baltimore City | −0.2364\*\* | 0.0983 | 0.016 |
| Washington DC | 0.3742\*\*\* | 0.1269 | 0.003 |
| Virginia | 0.2043\* | 0.1197 | 0.088 |
| Delaware, Pennsylvania, West Virginia | −0.2775 | 0.2094 | 0.185 |
| ***Boundaries*** |  |  |  |
| Outside the origin county | −0.3124\*\*\* | 0.0861 | <0.001 |
| ***Interactions with ln(distance)*** |  |  |  |
| Ln(distance) × income < \\$50k | −0.1206\* | 0.0664 | 0.069 |
| Ln(distance) × income \$≥q\$ \\$100k | 0.1157\* | 0.0634 | 0.068 |
| Ln(distance) × worker | 0.3775\*\*\* | 0.0556 | <0.001 |
| ***Attraction*** |  |  |  |
| Ln(1 + office jobs) | 0.5440\*\*\* | 0.0239 | <0.001 |

<p class='estnote'>Observations: 1,259; alternatives: 1,588 zones; parameters: 16. LL(0) = −9,657.1; LL(β̂) = −6,819.3. Hold-out sample: 1,348 records, LL per record −5.625 (estimation sample −5.416).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted. Destinations: the survey's census tract, matched to the model zones by the area of their overlap. Estimation half of the Regional Travel Survey. Attraction: βln(1+x<sub>j</sub>), x<sub>j</sub> the office jobs of zone j. Distance: car distance from the home (km), piecewise linear with the slope per km in each band; ln(distance) interactions with person, household and arrival-time flags; land-use mix: entropy of the job and population shares (0–1).</p>

![Work business, other persons: hold-out records by PUMA, observed and model, and model minus observed.](../../assets/img/estimates/fig_daymap_loc_wbother_holdout_map.png)
<p class="estnote">Work business, other persons: hold-out records by PUMA, observed and model, and model minus observed.</p>

### Work trips of persons who work at home

Location of the work trips of persons whose usual workplace is home.

<!-- est:DAYMAP/09_work_trips_home_workers -->

<div class="estfit"><span>N = 366</span><span>K = 5</span><span>LL(β̂) = −1,640.9</span><span>ρ̄² = 0.430</span><span>Hold-out: LL per record −4.389</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***Distance and impedance*** |  |  |  |
| Distance (km) | −0.0183\*\*\* | 0.0050 | <0.001 |
| Ln(distance, km) | −1.4001\*\*\* | 0.1388 | <0.001 |
| ***Same zone*** |  |  |  |
| Intrazonal (destination = home zone) | 1.3040\*\*\* | 0.2615 | <0.001 |
| ***Boundaries*** |  |  |  |
| Outside the origin county | −0.4580\*\* | 0.1903 | 0.016 |
| ***Attraction*** |  |  |  |
| Ln(1 + office jobs) | 0.5299\*\*\* | 0.0466 | <0.001 |

<p class='estnote'>Observations: 366; alternatives: 1,588 zones; parameters: 5. LL(0) = −2,885.7; LL(β̂) = −1,640.9. Hold-out sample: 427 records, LL per record −4.389 (estimation sample −4.483).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted. Destinations: the survey's census tract, matched to the model zones by the area of their overlap. Estimation half of the Regional Travel Survey. Attraction: βln(1+x<sub>j</sub>), x<sub>j</sub> the office jobs of zone j. Distance: car distance from home (km).</p>

![Work trips of home workers: hold-out records by PUMA, observed and model, and model minus observed.](../../assets/img/estimates/fig_daymap_loc_wahb_holdout_map.png)
<p class="estnote">Work trips of home workers: hold-out records by PUMA, observed and model, and model minus observed.</p>

### School and daycare without a school record

One pooled model for school episodes of persons without a school record and daycare of children under 5, with a purpose scale.

<!-- est:DAYMAP/10_school_daycare_without_record_pooled -->

<div class="estfit"><span>N = 846</span><span>K = 9</span><span>LL(β̂) = −3,798.5</span><span>ρ̄² = 0.440</span><span>Hold-out: LL per record −4.396</span></div>

| Variable | Coefficient | Robust s.e. | p |
|---|---:|---:|---:|
| ***School and daycare: distance and impedance*** |  |  |  |
| Ln(distance, km) | −1.0600\*\*\* | 0.0618 | <0.001 |
| ***School and daycare: land use*** |  |  |  |
| Ln(zone area, km²) | 0.1238\*\*\* | 0.0463 | 0.007 |
| Land-use mix (entropy) | 1.2281\*\*\* | 0.2069 | <0.001 |
| ***School and daycare: boundaries*** |  |  |  |
| Outside the origin county | −0.5883\*\*\* | 0.1177 | <0.001 |
| Outside the origin state | −0.4893\*\*\* | 0.1660 | 0.003 |
| ***School and daycare: distance and impedance*** |  |  |  |
| Car generalised time (min) | −0.0447\*\*\* | 0.0043 | <0.001 |
| ***School: attraction*** |  |  |  |
| Ln(1 + school enrolment), non-student school | 0.5437\*\*\* | 0.0814 | <0.001 |
| ***Daycare: attraction*** |  |  |  |
| Ln(1 + school enrolment), daycare | 0.1261\*\*\* | 0.0334 | <0.001 |
| ***Daycare: scale*** |  |  |  |
| Scale μ (p against 1) | 1.2389\*\*\* | 0.0453 | <0.001 |

<p class='estnote'>Observations: 846; alternatives: 1,588 zones; parameters: 9. LL(0) = −6,793.7; LL(β̂) = −3,798.5. Hold-out sample: 839 records, LL per record −4.396 (estimation sample −4.490).</p>

<!-- /est -->

<p class='estnote'>Estimation: maximum likelihood on the full choice set, robust sandwich covariance, unweighted. Destinations: the survey's census tract, matched to the model zones by the area of their overlap. Estimation half of the Regional Travel Survey. Attraction: β_pln(1+x<sub>j</sub>), x<sub>j</sub> the school enrolment of zone j, one coefficient per purpose. Zone area in km², at least 0.05 km². Distance: car distance from home (km); land-use mix: entropy of the job and population shares (0–1).</p>

![School and daycare without a record: hold-out records by PUMA, observed and model, and model minus observed.](../../assets/img/estimates/fig_daymap_loc_edu_holdout_map.png)
<p class="estnote">School and daycare without a record: hold-out records by PUMA, observed and model, and model minus observed.</p>
