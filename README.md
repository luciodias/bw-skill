# OpenCode skill: Brightway25 + Marimo

Agent skill for **OpenCode** to write **single-file Marimo** notebooks with
**Brightway25**, prioritizing **free databases** (`biosphere3`, `Mobility example`),
using **PEP 723** inline metadata and **headless tests**.

The skill is discovered automatically when the repository or skill folder is installed
in a project under `.opencode/skills/brightway25-marimo/SKILL.md`.

## Quickstart

### Install directly from GitHub (OpenCode HTTP catalog)

Add the catalog URL to `opencode.json` (or `opencode.jsonc`) in your project:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": [
    "https://raw.githubusercontent.com/luciodias/bw-skill/main/.opencode/skills"
  ]
}
```

OpenCode downloads the skill files listed in `.opencode/skills/index.json`. The catalog
version is bumped whenever the published files change.

### Install by copying files into a project

```bash
git clone --depth 1 https://github.com/luciodias/bw-skill /tmp/bw-skill && \
mkdir -p .opencode/skills && \
cp -r /tmp/bw-skill/.opencode/skills/brightway25-marimo .opencode/skills/
```

### Install globally (all projects)

```bash
git clone --depth 1 https://github.com/luciodias/bw-skill /tmp/bw-skill && \
mkdir -p ~/.config/opencode/skills && \
cp -r /tmp/bw-skill/.opencode/skills/brightway25-marimo ~/.config/opencode/skills/
```

### Reference the repository as a git submodule

```bash
git submodule add https://github.com/luciodias/bw-skill vendor/bw-skill
```

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["vendor/bw-skill/.opencode/skills"]
}
```

### Run the example and tests

```bash
# Run the PEP 723 tests (creates an isolated environment with uv)
uv run .opencode/skills/brightway25-marimo/tests/test_skill.py

# Open the example in Marimo
uv run --with marimo marimo edit --sandbox \
  .opencode/skills/brightway25-marimo/examples/mobility_lca.py

# Validate the notebook
uv run --with marimo marimo check \
  .opencode/skills/brightway25-marimo/examples/mobility_lca.py
```

The example uses only data bundled in `bw2io` and calculates 1 km of
`Driving an combustion car` with `("IPCC", "simple")` → `0.1549075 kg CO₂-eq`.
No download or login is needed; the Brightway data directory lives in
`BRIGHTWAY2_DIR` (or `./.brightway` when unset).

> Local Termux/proot note: `uv` may not auto-detect the managed Python 3.12 here. If you
> see `No interpreter found for Python >=3.11, <3.13`, pass the interpreter explicitly:
>
> ```bash
> uv run --python /root/.local/share/uv/python/cpython-3.12.16-linux-aarch64-gnu/bin/python3.12 \
>   .opencode/skills/brightway25-marimo/tests/test_skill.py
> ```

## Repository layout

```text
.opencode/skills/
├── index.json                    # HTTP catalog for direct install from GitHub
└── brightway25-marimo/
    ├── SKILL.md                  # main skill instructions
    ├── references/
    │   ├── free-databases.md     # bundled free data and public projects
    │   ├── api-cheatsheet.md     # verified Brightway25 API
    │   └── marimo-and-testing.md # Marimo patterns, PEP 723, and tests
    ├── examples/
    │   └── mobility_lca.py       # complete offline Marimo notebook (PEP 723)
    └── tests/
        └── test_skill.py         # PEP 723 tests (marimo check + headless export)
```

## What the skill covers

- Rules for generating a single `.py` Marimo notebook with PEP 723 at the top and Python
  3.11–3.12.
- Local `BRIGHTWAY2_DIR` set **before** importing `bw2data`.
- Idempotent setup with `biosphere3` + `Mobility example` (offline) and
  `bw2io.install_project` for public projects without login (`BAFU-2025-v2`, `forwast`,
  `USEEIO-1.1`, examples).
- Notes on ecoinvent (requires login) and on the known `bi.bw2setup()` failure on the
  current stack, with a workaround for bundled LCIA methods.
- Essential API: projects, databases, activities, exchanges, methods, `LCA`, `MultiLCA`,
  and `ContributionAnalysis`.
- Marimo patterns (`mo.ui.*`, `mo.stop`, cells, dependencies) and tests with
  `marimo check` + `marimo export html` in a temporary directory.
