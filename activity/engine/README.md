# TOMO Java source (ABIT code base)

TOMO (Tour-based Mobility Orchestrator) is the activity model of GLATSim, built on the ABIT code base.
Code base: ABIT (origin https://github.com/msmobility/abit.git), branch `maryland-2026`, HEAD 0af0df5.
The last changes are uncommitted in the working tree: MarylandDestinationChoice, MarylandTashaGenerator, MarylandTourNestedModeChoice (package `abm.models.maryland`).
- `TOMO/src/main/java`: the full source tree as used (including those changes) and `TOMO/pom.xml`; resources (22 MB of input data) are not copied.
- `abit_changes.patch`: `git diff HEAD` of the three files.
Build: `mvn compile` in `TOMO/`, or javac into `WORKSPACE/3_abit/classes` as pipeline/run_chain.py `compile_abit` does; main class `abm.RunAbitMarylandLos`.
