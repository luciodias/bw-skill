# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#   "brightway25==1.1.1",
#   "marimo>=0.24",
#   "pandas",
# ]
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Brightway25 + Marimo — offline demo with bundled data

    This notebook uses only free databases already bundled in the `bw2io` package:

    - `biosphere3` (elementary flows);
    - `Mobility example` (educational mobility database);
    - `("IPCC", "simple")` method (1 CF: CO₂, factor 1).

    Nothing is downloaded from the internet. The Brightway data directory lives in
    `./.brightway` (or in `BRIGHTWAY2_DIR`, if defined).
    """)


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
    _ = data_dir  # ensure BRIGHTWAY2_DIR is defined before importing bw2data
    import bw2data as bd
    import bw2io as bi

    return bd, bi


@app.cell
def _(bd, bi):
    PROJECT = "bw25-marimo-demo"
    bd.projects.set_current(PROJECT)

    if "biosphere3" not in bd.databases:
        bi.create_default_biosphere3()
    if "Mobility example" not in bd.databases:
        bi.data.add_example_database()
    return (PROJECT,)


@app.cell
def _(PROJECT, bd, mo):
    mo.md(
        f"""
        **Active project:** `{PROJECT}`  
        **Available databases:** `{", ".join(sorted(bd.databases))}`  
        **Available methods:** `{", ".join(" / ".join(m) for m in bd.methods)}`
        """
    )


@app.cell
def _(bd, mo):
    db = bd.Database("Mobility example")
    activities = sorted(db, key=lambda act: act["name"])
    activity_picker = mo.ui.dropdown(
        options={f"{act['name']} ({act.get('unit') or ''})": act for act in activities},
        value="Driving an combustion car (kilometer)",
        label="Activity",
    )
    amount_input = mo.ui.number(value=1.0, start=0.0, step=0.1, label="Amount")
    mo.vstack([activity_picker, amount_input])
    return activity_picker, amount_input


@app.cell
def _(activity_picker, amount_input):
    from bw2analyzer import ContributionAnalysis
    from bw2calc import LCA

    activity = activity_picker.value
    lca = LCA({activity: amount_input.value}, method=("IPCC", "simple"))
    lca.lci()
    lca.lcia()

    analysis = ContributionAnalysis()
    top_processes = analysis.annotated_top_processes(lca, limit=5)
    return activity, lca, top_processes


@app.cell
def _(activity, amount_input, lca, mo, top_processes):
    import pandas as pd

    rows = []
    for score, supply, proc in top_processes:
        share = 100.0 * float(score) / lca.score if lca.score else 0.0
        rows.append(
            {
                "Process": proc["name"],
                "Impact (kg CO₂-eq)": round(float(score), 6),
                "Share (%)": round(share, 1),
            }
        )
    table = pd.DataFrame(rows)

    mo.vstack(
        [
            mo.md(
                f"### Result for {amount_input.value:g} {activity.get('unit') or 'unit(s)'} "
                f"of `{activity['name']}`"
            ),
            mo.stat(
                value=f"{lca.score:.4f}",
                label="Total",
                caption="kg CO₂-eq · IPCC simple method",
                bordered=True,
            ),
            mo.ui.table(table, selection=None),
        ]
    )


if __name__ == "__main__":
    app.run()
