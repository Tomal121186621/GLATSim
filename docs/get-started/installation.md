# Installation

## Requirements

| Software | Version | Used by |
|---|---|---|
| Python | 3.10 or later | every step |
| Java (JDK) | 21 | SILO, TOMO (Tour-based Mobility Orchestrator), MATSim |
| Maven | 3.9 or later | building the Java engines |
| Memory | 48 GB or more | SILO (24 GB heap), TOMO (32 GB), MATSim (32 GB) |

## 1. Get the code and the `glatsim` command

```bash
git clone https://github.com/Tomal121186621/GLATSim.git
cd GLATSim
python -m venv .venv && source .venv/bin/activate
pip install -e ".[population,docs]"
glatsim --help
```

`pip install -e .` installs the `glatsim` command from your clone, so it always runs the code you have checked out.

## 2. Configure

```bash
cp glatsim.example.toml glatsim.toml
```

Set `paths.workspace` to the folder that holds the data and receives the runs, and the locations of the external
checkouts (the zone resources of the ABIT code base, MATSim inputs). Then check:

```bash
glatsim config
```

## 3. Estimation environment

```bash
python -m venv ~/.venvs/biogeme
~/.venvs/biogeme/bin/pip install biogeme==3.3.5 pandas pyarrow matplotlib ipykernel nbformat
~/.venvs/biogeme/bin/python -m ipykernel install --user --name biogeme --display-name "Python (biogeme)"
```

Set `python.biogeme` in `glatsim.toml` to this interpreter.

## 4. The Java engines

=== "SILO"

    ```bash
    git clone https://github.com/msmobility/silo.git && cd silo
    git checkout 3066ca9
    git apply ../GLATSim/landuse/engine/silo_changes.patch
    cp -R ../GLATSim/landuse/engine/src/* .
    mvn compile -pl siloCore,extensions/schools,useCases/maryland
    ```

=== "TOMO"

    ```bash
    cd activity/engine/TOMO
    mvn compile                     # main class abm.RunAbitMarylandLos
    ```

    The engine is built on the ABIT code base and reads its zone resources from the checkout set as `paths.abit_home`.

=== "MATSim runner"

    ```bash
    cd assignment/engine/matsim-run
    mvn package                     # → target/baltimore-matsim-1.0.jar (MATSim 2024.0)
    ```

## 5. Data

GLATSim ships no data. Download the public sources and request the restricted ones as listed in
[Input data](../inputs-outputs/inputs.md), into the workspace. After the land-use coefficients are written, copy the
engine input files into the workspace with:

```bash
glatsim sync
```
