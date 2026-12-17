# Marimo + PEP 723 + tests

## Single-file Marimo notebook structure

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

__generated_with = "0.24.0"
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
    _ = data_dir  # explicit dependency: ensures BRIGHTWAY2_DIR is set before the import
    import bw2data as bd
    import bw2io as bi

    return bd, bi


if __name__ == "__main__":
    app.run()
```

Important points:

- The `# /// script ... # ///` block must be the **first content in the file**.
- Each cell is an `@app.cell` function that takes variable names from other cells as
  parameters and returns a tuple with the names it wants to expose.
- To force a dependency on a variable without using it, write `_ = variable` inside the
  cell (and include the name in the function signature).
- Name the function `_()` when the cell takes no variables.
- Do not put executable code at the top of the file besides `import marimo`,
  `__generated_with`, and `app = marimo.App(...)`.
- Markdown cells: `@app.cell(hide_code=True)` with `mo.md("""...""")`.
- Reactive widgets: `mo.ui.dropdown`, `mo.ui.number`, `mo.ui.slider`, `mo.ui.text`,
  `mo.ui.checkbox`, `mo.ui.button`/`mo.ui.run_button`, `mo.ui.table`.
- Layout: `mo.vstack([...])`, `mo.hstack([...])`, `mo.stat(...)`,
  `mo.ui.tabs({...})`, `mo.accordion({...})`.
- Guards: `mo.stop(condition, mo.md("Message"))` stops the cell without raising.
- For tables use `pandas.DataFrame` (or `mo.ui.table(df)` for an interactive table).

## Widgets with Brightway activities

```python
@app.cell
def _(bd, mo):
    candidates = sorted(bd.Database("Mobility example"), key=lambda a: a["name"])
    picker = mo.ui.dropdown(
        options={f"{a['name']} ({a.get('unit') or ''})": a for a in candidates},
        value="Driving an combustion car (kilometer)",
        label="Activity",
    )
    amount = mo.ui.number(value=1.0, start=0.0, step=0.1, label="Amount")
    mo.vstack([picker, amount])
    return amount, picker
```

The selected value is `picker.value` (the `Activity` object itself); the number is
`amount.value`.

## PEP 723

- `requires-python`: use `">=3.11,<3.13"` for Brightway25 (tested on 3.12).
- `dependencies`: always include `brightway25` and `marimo`; include `pandas` if using
  DataFrames; include `plotly` only if you actually use charts (avoid unnecessary
  dependencies).
- Pin `brightway25==1.1.1` or a compatible range when reproducibility matters.
- To run the notebook directly as an app:
  `uv run examples/mobility_lca.py` (the `if __name__ == "__main__": app.run()` block
  starts the server).
- To open it in the editor with an isolated environment:
  `uv run --with marimo marimo edit --sandbox examples/mobility_lca.py`
  or simply `marimo edit --sandbox examples/mobility_lca.py` (requires `uv`).

## Recommended tests

1. **Marimo syntax/style**: `marimo check notebook.py` (drop `--strict` if there are only
   informational warnings).
2. **Headless execution**: `marimo export html notebook.py -o /tmp/out.html` in a
   temporary directory with a temporary `BRIGHTWAY2_DIR`; verify that the HTML was
   generated and contains the expected result (e.g., `0.1549`).
3. **PEP 723 metadata**: verify that the file starts with `# /// script` and contains
   `brightway25` in its dependencies.
4. **Do not pollute the environment**: run tests with `BRIGHTWAY2_DIR` pointing to
   `tmp_path / ".brightway"`; never use the user's default directory.
5. **Test with `pytest` as a PEP 723 script** (also works via `pytest` if the environment
   has the dependencies):

```python
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#   "brightway25==1.1.1",
#   "marimo>=0.24",
#   "pandas",
#   "pytest>=8",
# ]
# ///
import os
from pathlib import Path
import subprocess
import sys

def test_example_runs(tmp_path):
    notebook = Path(__file__).parent / "example.py"
    out = tmp_path / "out.html"
    subprocess.run(
        [sys.executable, "-m", "marimo", "export", "html", str(notebook), "-o", str(out)],
        check=True,
        cwd=tmp_path,
        env={**os.environ, "BRIGHTWAY2_DIR": str(tmp_path / ".brightway")},
    )
    assert out.is_file()

if __name__ == "__main__":
    sys.exit(__import__("pytest").main([__file__, "-v"]))
```

Useful commands:

```bash
uv run tests/test_skill.py                 # run the PEP 723 test with pytest
uv run --with pytest pytest tests/         # alternative if you want to collect with pytest
marimo check examples/mobility_lca.py
marimo export html examples/mobility_lca.py -o /tmp/mobility.html
```
