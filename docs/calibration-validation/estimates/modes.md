# Tour and leg modes

Tour mode choice by segment, the joint-tour models of the household representative and the mode of the legs of
transit tours. These models are being estimated again with the availability rules of the simulation; **their
estimates will be posted with the final runs**. This page states their structure.

## Tour mode choice

| Model | Decision maker | Alternatives |
|---|---|---|
| Work tours | Person | Car driver, car passenger, bus, train, walk, bicycle |
| School tours | Person | The same six |
| Shopping tours | Person | The same six |
| Other tours (recreation, accompanying, other errands) | Person | The same six |
| Joint shopping tours | Household representative | Modes of the group |
| Joint recreation and other tours | Household representative | Modes of the group |

Car driver is the reference alternative. Each model holds mode constants, level-of-service terms (travel time and
cost, or distance), person and household variables, the area type of home and destination, the paid-parking share at
the destination and whether the tour has stops.

Bus and train are available only when both halves of the tour have a routed transit path in the timetable of their
period; the same rule holds in estimation and in the simulation. The other availability rules are part of the
re-estimation.

## Legs of transit tours

A multinomial logit over transit, walk, car passenger, car driver and bicycle gives the mode of each leg of a tour
whose main mode is bus or train. Transit is available on a leg only with a routed transit path.
