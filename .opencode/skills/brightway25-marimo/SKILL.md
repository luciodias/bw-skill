---
name: Brightway25 + Marimo
description: Crie, edite e teste notebooks/scripts Marimo em arquivo único com Brightway25 (bw2data, bw2io, bw2calc, bw2analyzer), usando PEP 723, testes headless e bancos de dados gratuitos já disponíveis no pacote (biosphere3, Mobility example) ou projetos públicos sem login. Use sempre que a tarefa envolver ACV/LCA com Brightway25 e Marimo.
---

# Brightway25 + Marimo (dados gratuitos, PEP 723, testes)

## Regras rápidas

- Entregue **um único arquivo `.py` de notebook Marimo** (não use `.ipynb` nem divida em vários módulos). Só o teste fica em arquivo separado.
- Coloque os **metadados PEP 723 no topo do arquivo**, antes de `import marimo`. Use `requires-python = ">=3.11,<3.13"` (3.12 é a versão testada; Brightway25 suporta até 3.13).
- Defina `BRIGHTWAY2_DIR` para uma pasta local **antes de importar `bw2data`** (ex.: `./.brightway`). Nunca grave em `~` nem dependa do projeto `default` da máquina.
- Prefira os **bancos gratuitos já incluídos no pacote**:
  - `biosphere3` via `bw2io.create_default_biosphere3()`
  - `Mobility example` via `bw2io.data.add_example_database()` (cria também o método `("IPCC", "simple")`)
  - Projetos públicos sem login via `bw2io.install_project(...)`: `BAFU-2025-v2`, `forwast`, `USEEIO-1.1`, `regionalization-example`, `spatiotemporal-example`, `multifunctional-demo`.
  - **Não** use ecoinvent completo sem credenciais: ele exige login (`import_ecoinvent_release`). Os arquivos `ecoinvent-*-biosphere` públicos contêm só o biosphere.
- Torne o setup **idempotente** (`if "db" not in bd.databases: ...`) para o notebook poder ser reexecutado.
- **Não invente** nomes/códigos de atividades, flows ou métodos. Consulte `bd.databases`, `bd.methods`, `bd.Database(nome)` e `act.technosphere()/act.biosphere()`; selecione atividades por `db.get(name=...)` ou por dropdown montado a partir do banco.
- Mantenha as células pequenas: uma célula para ambiente/imports, uma para setup, uma para controles `mo.ui.*`, uma para cálculo, uma para apresentação.
- Teste sempre com `marimo check` e `marimo export html` headless, com `BRIGHTWAY2_DIR` isolado em diretório temporário.

## Fluxo de trabalho

1. Consulte `references/free-databases.md` para escolher o banco e o padrão de setup.
2. Use `references/api-cheatsheet.md` para a API verificada (versões atuais: brightway25 1.1.1, bw2data 4.8, bw2io 0.9.17, bw2calc 4.2.0, bw2analyzer 0.11.8).
3. Siga `references/marimo-and-testing.md` para estrutura das células, PEP 723 e testes.
4. Parta de `examples/mobility_lca.py` (exemplo completo, offline, com PEP 723) e cubra com testes como `tests/test_skill.py`.

## Receita mínima (offline, dados embutidos)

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
    _ = data_dir  # garante ordem: BRIGHTWAY2_DIR já está definido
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
    lca.score  # 0.1549075 kg CO2-eq (método IPCC simple)
    return (act, lca)


@app.cell
def _(mo, lca):
    mo.stat(value=f"{lca.score:.4f}", label="Total", caption="kg CO₂-eq")
    return


if __name__ == "__main__":
    app.run()
```

## Armadilhas conhecidas

- `bi.bw2setup()` em brightway25 1.1.1 / bw2io 0.9.17 pode falhar em `create_default_lcia_methods()` com `ValueError: Can't understand elementary flow identifier ['biosphere3', ...]`. Para demo offline use `create_default_biosphere3()` + `add_example_database()`. Se precisar dos métodos LCIA embutidos (ecoinvent 3.9), veja o workaround em `references/free-databases.md`.
- `BRIGHTWAY2_DIR` é lido quando `bw2data` é importado; definir depois não adianta.
- Chame `bd.projects.set_current(...)` antes de acessar `bd.databases`, `bd.methods` ou criar bancos.
- Métodos são tuplas, ex.: `("IPCC", "simple")`, `("CML v4.8 2016 no LT", ...)`.
- O `Mobility example` é didático: o método `("IPCC", "simple")` tem apenas 1 CF para CO₂ (fator 1); não é um método completo de mudança climática.
