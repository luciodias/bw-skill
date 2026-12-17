# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#   "brightway25==1.1.1",
#   "marimo>=0.24",
#   "pandas",
#   "pytest>=8",
# ]
# ///

"""Testes do skill Brightway25 + Marimo.

Execute com:
    uv run tests/test_skill.py
ou (em ambiente com as dependências):
    pytest tests/test_skill.py
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parents[1]
EXAMPLE = SKILL_DIR / "examples" / "mobility_lca.py"


def test_pep723_metadata_no_exemplo() -> None:
    text = EXAMPLE.read_text(encoding="utf-8")
    lines = text.splitlines()
    assert lines[0] == "# /// script", "PEP 723 deve estar no topo do arquivo"
    assert "# ///" in lines[1:20], "PEP 723 deve ser fechado com # ///"
    assert "requires-python" in text
    assert "brightway25" in text
    assert "marimo" in text
    assert "import marimo" in text


def test_marimo_check() -> None:
    subprocess.run(
        [sys.executable, "-m", "marimo", "check", str(EXAMPLE)],
        check=True,
        cwd=EXAMPLE.parent,
    )


def test_exemplo_executa_headless(tmp_path: Path) -> None:
    output = tmp_path / "mobility_lca.html"
    env = {
        **os.environ,
        "BRIGHTWAY2_DIR": str(tmp_path / ".brightway"),
    }
    subprocess.run(
        [
            sys.executable,
            "-m",
            "marimo",
            "export",
            "html",
            str(EXAMPLE),
            "-o",
            str(output),
        ],
        check=True,
        cwd=tmp_path,
        env=env,
        timeout=300,
    )

    assert output.is_file()
    assert output.stat().st_size > 0

    html = output.read_text(encoding="utf-8", errors="ignore")
    assert "0.1549" in html, "O resultado calculado deve aparecer no HTML exportado"
    assert "Driving an combustion car" in html


def test_brightway_offline_direto(tmp_path: Path) -> None:
    """Valida a receita mínima sem depender do notebook."""
    code = """
import os
from pathlib import Path

data_dir = Path(os.environ["BRIGHTWAY2_DIR"])
data_dir.mkdir(parents=True, exist_ok=True)

import bw2data as bd
import bw2io as bi
from bw2calc import LCA

bd.projects.set_current("teste")
if "biosphere3" not in bd.databases:
    bi.create_default_biosphere3()
if "Mobility example" not in bd.databases:
    bi.data.add_example_database()

act = bd.Database("Mobility example").get(name="Driving an combustion car")
lca = LCA({act: 1.0}, method=("IPCC", "simple"))
lca.lci()
lca.lcia()

assert abs(float(lca.score) - 0.1549075) < 1e-9, lca.score
assert "biosphere3" in bd.databases
assert "Mobility example" in bd.databases
assert ("IPCC", "simple") in bd.methods
"""
    env = {**os.environ, "BRIGHTWAY2_DIR": str(tmp_path / ".brightway")}
    subprocess.run([sys.executable, "-c", code], check=True, env=env, timeout=300)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
