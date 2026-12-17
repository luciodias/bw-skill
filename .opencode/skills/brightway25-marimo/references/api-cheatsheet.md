# Brightway25 — cola de API verificada

Importações padrão (depois de definir `BRIGHTWAY2_DIR`):

```python
import bw2data as bd
import bw2io as bi
from bw2calc import LCA, MultiLCA
from bw2analyzer import ContributionAnalysis
```

## Projetos e diretório de dados

```python
bd.projects.set_current("meu-projeto")   # cria se não existir
bd.projects.current                      # nome do projeto ativo
bd.projects.dir                          # Path da pasta do projeto
list(bd.projects)                        # projetos existentes
```

`BRIGHTWAY2_DIR` define a pasta base de dados/logs e deve ser exportado **antes** do
`import bw2data`. Exemplo:

```python
import os
from pathlib import Path

data_dir = Path(os.environ.get("BRIGHTWAY2_DIR", Path.cwd() / ".brightway")).resolve()
data_dir.mkdir(parents=True, exist_ok=True)
os.environ["BRIGHTWAY2_DIR"] = str(data_dir)
```

## Bancos e atividades

```python
list(bd.databases)                       # nomes dos bancos
db = bd.Database("Mobility example")
len(db)                                  # número de atividades
list(db)                                 # todas as atividades (Activity proxies)
db.get(name="Driving an combustion car") # busca por nome
db.get(code="...")                        # busca por code
db.search("car")                         # busca textual (retorna list)
```

Propriedades de uma atividade:

```python
act["name"], act["code"], act["unit"], act.get("location")
act.key                                  # (database, code)
act.id                                   # int id interno
```

Exchanges:

```python
for exc in act.technosphere():
    print(exc.input["name"], exc.amount, exc.unit)

for exc in act.biosphere():
    print(exc.input["name"], exc.input["categories"], exc.amount, exc.unit)
```

Criar banco/atividade manualmente (exemplo mínimo):

```python
if "foreground" not in bd.databases:
    db = bd.Database("foreground")
    db.register()

    act = db.new_activity(
        code="minha-atividade", name="Minha atividade", unit="unit", type="process"
    )
    act.save()

    # Em biosphere3 (bw2io 0.9.17) o flow existe como:
    # name="Carbon dioxide, fossil", categories=("air",)
    co2 = bd.Database("biosphere3").get(
        name="Carbon dioxide, fossil", categories=("air",)
    )

    exc = act.new_exchange(input=co2, amount=1.0, type="biosphere")
    exc.save()
```

> Ao criar exchanges de technosphere, o `input` é outra atividade; de biosphere, é um flow
> de `biosphere3`. Prefira consultar o banco real em vez de adivinhar nomes/categorias.
> No `Mobility example`, o flow `"CO2"` usado pelo método `("IPCC", "simple")` é uma
> atividade `type="emission"` do próprio banco `Mobility example`, não de `biosphere3`.

## Métodos LCIA

```python
list(bd.methods)                         # tuplas, ex.: ("IPCC", "simple")
method = ("IPCC", "simple")
bd.Method(method).load()                 # lista de (flow_id, fator)
bd.Method(method).metadata               # dict com descrição/unidade etc.
```

Métodos por busca:

```python
climate_methods = [m for m in bd.methods if "climate" in " ".join(m).lower()]
```

## Cálculo de LCA

```python
from bw2calc import LCA

act = bd.Database("Mobility example").get(name="Driving an combustion car")
lca = LCA({act: 1.0}, method=("IPCC", "simple"))
lca.lci()      # inventário (matrizes técnicas/biosféricas, supply_array etc.)
lca.lcia()     # caracterização
lca.score      # resultado (float)
```

- A demanda é `{atividade: quantidade}`; pode ter várias atividades.
- `lca.supply_array` é o vetor de escala (quanto de cada atividade é requerido).
- `lca.inventory` é a matriz esparsa de inventário; `lca.characterized_inventory` é a
  matriz após a caracterização (LCIA).
- `lca.demand` é o dicionário de demanda; `lca.demand_array` é o vetor.

MultiLCA (N atividades × N métodos):

```python
bd.calculation_setups["setup"] = {
    "inv": [{act1: 1.0}, {act2: 1.0}],
    "ia": [("IPCC", "simple")],
}
mlca = MultiLCA("setup")
mlca.results   # lista/array de resultados
mlca.methods
```

## Contribuições

```python
from bw2analyzer import ContributionAnalysis

ca = ContributionAnalysis()
top = ca.annotated_top_processes(lca, limit=5)
# cada item: (score_contribuicao, supply, Activity)
top_em = ca.annotated_top_emissions(lca, limit=5)
# cada item: (score_contribuicao, inventory_amount, Activity/flow)
```

Também disponíveis: `ca.top_processes(lca.characterized_inventory)`,
`ca.top_emissions(lca.characterized_inventory)`, `ca.annotated_top_processes(lca)`.

## Importação e setup gratuitos

```python
import bw2io as bi

if "biosphere3" not in bd.databases:
    bi.create_default_biosphere3()

if "Mobility example" not in bd.databases:
    bi.data.add_example_database()

# Projeto público (rede):
if "BAFU 2025 v2" not in bd.projects:
    bi.install_project("BAFU-2025-v2", "BAFU 2025 v2")
```

## Pegadinhas

- `bd.projects.set_current(...)` deve vir antes de qualquer acesso a bancos/métodos.
- `bd.databases`/`bd.methods` são mapeamentos especiais; use `list(...)` para inspecionar.
- Métodos são identificados por **tupla**, não por string.
- `add_example_database()` por padrão sobrescreve (`overwrite=True`); proteja com `if`.
- `bw2setup()` pode falhar na criação dos métodos LCIA na stack atual; veja
  `free-databases.md`.
