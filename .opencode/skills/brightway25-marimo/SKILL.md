---
name: Brightway25 + Marimo
description: Create, edit, and test single-file Marimo notebooks/scripts with Brightway25 (bw2data, bw2io, bw2calc, bw2analyzer), using PEP 723, headless tests, and free databases already bundled in the package (biosphere3, Mobility example) or public projects without login. Use whenever the task involves LCA with Brightway25 and Marimo.
---

# Brightway25 + Marimo (free data, PEP 723, tests)

## Quick rules

- Deliver **one single `.py` Marimo notebook file** (do not use `.ipynb` and do not split into multiple modules). Only the test goes in a separate file.
- Put the **PEP 723 metadata at the top of the file**, before `import marimo`. Use `requires-python = ">=3.11,<3.13"` (3.12 is the tested version; Brightway25 supports up to 3.13).
- Set `BRIGHTWAY2_DIR` to a local folder **before importing `bw2data`** (e.g., `./.brightway`). Never write to `~` or depend on the machine's `default` project.
- Prefer the **free databases already bundled in the package**:
  - `biosphere3` via `bw2io.create_default_biosphere3()`
  - `Mobility example` via `bw2io.data.add_example_database()` (also creates the `("IPCC", "simple")` method)
  - Public projects without login via `bw2io.install_project(...)`: `BAFU-2025-v2`, `forwast`, `USEEIO-1.1`, `regionalization-example`, `spatiotemporal-example`, `multifunctional-demo`.
  - **Do not** use full ecoinvent without credentials: it requires login (`import_ecoinvent_release`). The public `ecoinvent-*-biosphere` files contain only the biosphere database.
- Make setup **idempotent** (`if "db" not in bd.databases: ...`) so the notebook can be re-run safely.
- **Never invent** activity names/codes, flows, or methods. Inspect `bd.databases`, `bd.methods`, `bd.Database(name)`, and `act.technosphere()/act.biosphere()`; select activities with `db.get(name=...)` or a dropdown built from the database.
- Keep cells small: one cell for environment/imports, one for setup, one for `mo.ui.*` controls, one for calculation, one for presentation.
- Always test with `marimo check` and headless `marimo export html`, using an isolated temporary `BRIGHTWAY2_DIR`.

## Workflow

1. Read `references/free-databases.md` to choose the database and setup pattern.
2. Use `references/api-cheatsheet.md` for the verified API (current versions: brightway25 1.1.1, bw2data 4.8, bw2io 0.9.17, bw2calc 4.2.0, bw2analyzer 0.11.8).
3. Follow `references/marimo-and-testing.md` for cell structure, PEP 723, and tests.
4. Start from `examples/mobility_lca.py` (complete offline example with PEP 723) and cover it with tests like `tests/test_skill.py`.

## Minimal recipe (offline, bundled data)

```python
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#   "brightway25==1.1.1",
#   "marimo>=0.24",
#   "pandas",
# ]
# ///

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _():
    import os
    from pathlib import Path

    data_dir = Path(os.environ.get("BRIGHTWAY2_DIR", Path.cwd() / ".brightway")).resolve()
    data_dir.mkdir(parents=True, exist_ok=True)
    os.environ["BRIGHTWAY2_DIR"] = str(data_dir)
    return (data_dir,)


@app.cell
def _(data_dir):
    _ = data_dir  # enforce ordering: BRIGHTWAY2_DIR is defined before the import
    import bw2data as bd
    import bw2io as bi

    bd.projects.set_current("demo-local")
    if "biosphere3" not in bd.databases:
        bi.create_default_biosphere3()
    if "Mobility example" not in bd.databases:
        bi.data.add_example_database()
    return bd, bi


@app.cell
def _(bd):
    from bw2calc import LCA

    act = bd.Database("Mobility example").get(name="Driving an combustion car")
    lca = LCA({act: 1.0}, method=("IPCC", "simple"))
    lca.lci()
    lca.lcia()
    lca.score  # 0.1549075 kg CO2-eq (IPCC simple method)
    return (act, lca)


@app.cell
def _(mo, lca):
    mo.stat(value=f"{lca.score:.4f}", label="Total", caption="kg CO₂-eq")
    return


if __name__ == "__main__":
    app.run()
```

## Known pitfalls

- `bi.bw2setup()` in brightway25 1.1.1 / bw2io 0.9.17 may fail inside `create_default_lcia_methods()` with `ValueError: Can't understand elementary flow identifier ['biosphere3', ...]`. For an offline demo, use `create_default_biosphere3()` + `add_example_database()`. If you need the bundled LCIA methods (ecoinvent 3.9), see the workaround in `references/free-databases.md`.
- `BRIGHTWAY2_DIR` is read when `bw2data` is imported; setting it afterward has no effect.
- Call `bd.projects.set_current(...)` before accessing `bd.databases`, `bd.methods`, or creating databases.
- Methods are tuples, e.g., `("IPCC", "simple")`, `("CML v4.8 2016 no LT", ...)`.
- `Mobility example` is didactic: the `("IPCC", "simple")` method has only 1 CF for CO₂ (factor 1); it is not a complete climate change method.
