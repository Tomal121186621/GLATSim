# Traffic

The 2024 assignment is compared with the MDOT SHA counts (average annual weekday traffic), the FHWA continuous count
stations, the screenlines, the MDOT SHA mileage and the transit boardings of the National Transit Database. The
assignment carries the trips of the synthetic persons only: trucks, commercial vehicles and traffic from outside the
model area are not simulated, so ratios below 1 are expected, most of all outside the peaks and on roads with much
freight. No count is used to set any speed, capacity or demand.

!!! note "Results with the final runs"
    The models changed after the last published results. The results of this page will be posted when the final runs
    are complete: three independent chains (seeds 1 to 3) of land use 2016–2024, activities and traffic of 2024.

## What is compared

| Topic | Model output | Observed |
|---|---|---|
| Daily volumes | Weekday link volumes at the count stations, by road class and volume group, with and without trucks in the counts | MDOT SHA counts, 2024 |
| Through the day | Hourly volumes at the continuous count stations | FHWA Travel Monitoring Analysis System, 2024 |
| Screenlines and cordons | Volumes crossing the Baltimore City cordon, the Beltway cordon and the harbour | MDOT SHA counts |
| Interstates | Volumes station by station on the Interstates of the region | MDOT SHA counts |
| Vehicle-miles | Vehicle-miles by county and road class | MDOT SHA mileage reports |
| Transit | Boardings by mode of the Maryland Transit Administration | National Transit Database, 2017/18 and 2024 |
| Trip lengths | Car trip lengths and times | Travel survey; ACS 2024 commute times |

The set-up of the assignment is on [Traffic assignment](../../model-design/assignment.md) and
[Public transit](../../model-design/transit.md).
