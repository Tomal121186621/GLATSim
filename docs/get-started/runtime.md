# Runtime and storage

Measured on the development machine (Apple M5 Pro, 18 cores, 48 GB memory).

| Step | Heap | Threads | Time | Disk |
|---|---|---|---|---|
| CVAE training | – | CPU or GPU | early stopping | – |
| Base population export | – | – | – | about 1.1 GB of CSV (persons 0.7 GB) |
| SILO calibration round, 2016–2020 | 24 GB | 12 | about 50 to 70 min | |
| SILO run, 2016–2024 | 24 GB | 12 | about 1 h 45 min to 2 h 50 min | about 11 GB per run |
| DAYMAP (Daily Activity Model for Agent Plans), 10 % of households | 32 GB | 12 | about 3 min | |
| MATSim plans (conversion, boundary attachment) | – | 1 | a few minutes | plans 0.5 GB |
| MATSim, 10 % sample, 100 iterations, capacity-constrained transit routing | 32 GB | 12 | about 11 to 14 h per seed | events 1.3 GB |
| Transit mapping (pt2matsim) | ≤ 9 GB | – | – | |

!!! tip "Disk"
    Extract the hourly link volumes after each seed (`assignment/validation/extract_link_hours.py`) and delete the
    events file; a three-seed run needs about 25 GB free.
