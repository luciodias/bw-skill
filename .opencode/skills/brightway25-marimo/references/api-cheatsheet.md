# Brightway25 — verified API cheat sheet

Standard imports (after setting `BRIGHTWAY2_DIR`):

```python
import bw2data as bd
import bw2io as bi
from bw2calc import LCA, MultiLCA
from bw2analyzer import ContributionAnalysis
```

## Projects and data directory

```python
bd.projects.set_current("my-project")    # creates it if it does not exist
bd.projects.current                      # active project name
bd.projects.dir                          # Path to the project folder
list(bd.projects)                        # existing projects
```

`BRIGHTWAY2_DIR` sets the base data/logs folder and must be set **before**
`import bw2data`. Example:

```python
import os
from pathlib import Path

data_dir = Path(os.environ.get("BRIGHTWAY2_DIR", Path.cwd() / ".brightway")).resolve()
data_dir.mkdir(parents=True, exist_ok=True)
os.environ["BRIGHTWAY2_DIR"] = str(data_dir)
```

## Databases and activities

```python
list(bd.databases)                       # database names
db = bd.Database("Mobility example")
len(db)                                  # number of activities
list(db)                                 # all activities (Activity proxies)
db.get(name="Driving an combustion car") # lookup by name
db.get(code="...")                       # lookup by code
db.search("car")                         # text search (returns a list)
```

Activity properties:

```python
act["name"], act["code"], act["unit"], act.get("location")
act.key                                  # (database, code)
act.id                                   # internal int id
```

Exchanges:

```python
for exc in act.technosphere():
    print(exc.input["name"], exc.amount, exc.unit)

for exc in act.biosphere():
    print(exc.input["name"], exc.input["categories"], exc.amount, exc.unit)
```

Create a database/activity manually (minimal example):

```python
if "foreground" not in bd.databases:
    db = bd.Database("foreground")
    db.register()

    act = db.new_activity(
        code="my-activity", name="My activity", unit="unit", type="process"
    )
    act.save()

    # In biosphere3 (bw2io 0.9.17) the flow exists as:
    # name="Carbon dioxide, fossil", categories=("air",)
    co2 = bd.Database("biosphere3").get(
        name="Carbon dioxide, fossil", categories=("air",)
    )

    exc = act.new_exchange(input=co2, amount=1.0, type="biosphere")
    exc.save()
```

> For technosphere exchanges, `input` is another activity; for biosphere exchanges, it is
> a flow from `biosphere3`. Always inspect the real database instead of guessing
> names/categories. In `Mobility example`, the `"CO2"` flow used by the
> `("IPCC", "simple")` method is an activity with `type="emission"` in the
> `Mobility example` database itself, not in `biosphere3`.

## LCIA methods

```python
list(bd.methods)                         # tuples, e.g. ("IPCC", "simple")
method = ("IPCC", "simple")
bd.Method(method).load()                 # list of (flow_id, factor)
bd.Method(method).metadata               # dict with description/unit etc.
```

Searching methods:

```python
climate_methods = [m for m in bd.methods if "climate" in " ".join(m).lower()]
```

## LCA calculation

```python
from bw2calc import LCA

act = bd.Database("Mobility example").get(name="Driving an combustion car")
lca = LCA({act: 1.0}, method=("IPCC", "simple"))
lca.lci()      # inventory (technosphere/biosphere matrices, supply_array, etc.)
lca.lcia()     # characterization
lca.score      # result (float)
```

- Demand is `{activity: amount}`; multiple activities are allowed.
- `lca.supply_array` is the scaling vector (how much of each activity is required).
- `lca.inventory` is the sparse inventory matrix; `lca.characterized_inventory` is the
  matrix after characterization (LCIA).
- `lca.demand` is the demand dictionary; `lca.demand_array` is the vector.

MultiLCA (N activities × N methods):

```python
bd.calculation_setups["setup"] = {
    "inv": [{act1: 1.0}, {act2: 1.0}],
    "ia": [("IPCC", "simple")],
}
mlca = MultiLCA("setup")
mlca.results   # list/array of results
mlca.methods
```

## Contributions

```python
from bw2analyzer import ContributionAnalysis

ca = ContributionAnalysis()
top = ca.annotated_top_processes(lca, limit=5)
# each item: (contribution_score, supply, Activity)
top_em = ca.annotated_top_emissions(lca, limit=5)
# each item: (contribution_score, inventory_amount, Activity/flow)
```

Also available: `ca.top_processes(lca.characterized_inventory)`,
`ca.top_emissions(lca.characterized_inventory)`, `ca.annotated_top_processes(lca)`.

## Free import and setup

```python
import bw2io as bi

if "biosphere3" not in bd.databases:
    bi.create_default_biosphere3()

if "Mobility example" not in bd.databases:
    bi.data.add_example_database()

# Public project (network):
if "BAFU 2025 v2" not in bd.projects:
    bi.install_project("BAFU-2025-v2", "BAFU 2025 v2")
```

## Gotchas

- `bd.projects.set_current(...)` must come before any database/method access.
- `bd.databases`/`bd.methods` are special mappings; use `list(...)` to inspect them.
- Methods are identified by **tuple**, not by string.
- `add_example_database()` overwrites by default (`overwrite=True`); protect it with `if`.
- `bw2setup()` may fail while creating LCIA methods on the current stack; see
  `free-databases.md`.
