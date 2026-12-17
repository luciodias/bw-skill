# Free databases in Brightway25

Versions verified in 2026-12 (test environment): `brightway25 1.1.1`, `bw2data 4.8`,
`bw2io 0.9.17`, `bw2calc 4.2.0`, `bw2analyzer 0.11.8`.

## 1. Bundled with the `bw2io` package (work offline)

### `biosphere3`

```python
import bw2io as bi

if "biosphere3" not in bd.databases:
    bi.create_default_biosphere3()
```

- ~4,709 biosphere flows in `bw2io 0.9.17`.
- Requires no network or login.
- Use whenever you need elementary flows (emissions/resources).

### `Mobility example` (+ method `("IPCC", "simple")`)

```python
if "Mobility example" not in bd.databases:
    bi.data.add_example_database()
```

- Imports the bundled Excel file `bw2io/data/examples/sample_parameterized_database.xlsx`.
- Creates 9 activities (units, cars, steel, lithium, electricity, etc.) and the
  `("IPCC", "simple")` method with **1 CF: CO₂ with factor 1**. That `"CO2"` flow is an
  activity with `type="emission"` inside `Mobility example` itself (it is not a flow from
  `biosphere3`).
- Useful demo activities:
  - `Driving an combustion car` (unit: `kilometer`, Europe)
  - `Driving an electric car` (unit: `kilometer`, Europe)
  - `Electricity`, `Steel`, `Combustion car`, `Electric car`, `Electric car battery`
- Example result: 1 km of `Driving an combustion car` → `0.1549075` kg CO₂-eq.
- Also creates the parameter group `"Mobility exchanges"`.
- Re-running with `overwrite=True` (the default) deletes and recreates the database; for
  idempotency, guard it with `if "Mobility example" not in bd.databases:`.

### Bundled LCIA methods (`lcia_39_ecoinvent.zip`)

`bi.create_default_lcia_methods()` loads 762 methods (ecoinvent 3.9 base, names like
`("CML v4.8 2016 no LT", ...)`) **without network access**. However, with the current
`brightway25 1.1.1` + `bw2io 0.9.17` + `bw2data 4.8` combination, the call may fail with:

```text
ValueError: Can't understand elementary flow identifier ['biosphere3', '<uuid>'] in data line ...
```

Cause: in the `create_default_lcia_methods` shortcut, `obj["input"]` comes from JSON as a
`list`, but `Method.write` expects a `tuple`. Minimal workaround (use only if you need the
bundled methods; it is slow because it writes 762 methods):

```python
import bw2io as bi
from bw2io.importers.base_lcia import LCIAImporter

if "biosphere3" not in bd.databases:
    bi.create_default_biosphere3()

_orig = LCIAImporter._reformat_cfs
LCIAImporter._reformat_cfs = lambda self, ds: [
    (tuple(obj["input"]), obj["amount"]) for obj in ds
]
try:
    bi.create_default_lcia_methods()
finally:
    LCIAImporter._reformat_cfs = _orig
```

For a simple, fast notebook, prefer the offline demo with `Mobility example` and
`("IPCC", "simple")`.

### Bundled example files

```python
from bw2io.data import get_csv_example_filepath, get_xlsx_example_filepath

csv_path = get_csv_example_filepath()
xlsx_path = get_xlsx_example_filepath()
```

There are also `bw2io.get_csv_example_filepath()` and `bw2io.get_xlsx_example_filepath()`
at the top level of the package.

## 2. Public projects available for download (no login, require internet)

`bw2io.install_project` downloads `.tar.gz` archives from `https://files.brightway.dev/`
and restores a complete Brightway project. Current public keys:

| Key | Content |
|---|---|
| `BAFU-2025-v2` | BAFU 2025 v2 + biosphere (11,747 activities, 2,678 flows) |
| `forwast` | FORWAST database |
| `USEEIO-1.1` | US EEIO 1.1 |
| `regionalization-example` | Regionalized example |
| `spatiotemporal-example` | Spatiotemporal example |
| `multifunctional-demo` | Multifunctional example |
| `ecoinvent-3.8-biosphere` … `ecoinvent-3.12-biosphere` | Biosphere flows only |

```python
import bw2data as bd
import bw2io as bi

name = bi.install_project("BAFU-2025-v2", "BAFU 2025 v2")
bd.projects.set_current(name)
print(list(bd.databases), list(bd.methods)[:5])
```

- Downloads are cached at `Path(bd.projects._base_data_dir) / "bw2io_cache_dir"`.
- `bi.install_project` returns the project name; select it afterward with
  `bd.projects.set_current(name)`.
- `bi.get_projects()` lists available keys (fetches `projects-config.json`).
- **Full ecoinvent is not free**: `bi.import_ecoinvent_release(...)` requires ecoinvent
  username/password. Never put credentials in the notebook; read them from environment
  variables only if the user explicitly asks.

## 3. Other free network importers (avoid in simple scripts/tests)

- `bi.useeio20()` — downloads US EEIO 2.0 from LCACOMMONS.
- `bi.exiobase_monetary(...)` — downloads EXIOBASE from Zenodo.
- `bi.SimaProCSVImporter` / `CSVImporter` / `ExcelImporter` — for user-provided files.

The skill default is: **offline first** (`biosphere3` + `Mobility example`); public
downloads only when requested, with a note that network access is required.
