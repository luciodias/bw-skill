# Bancos de dados gratuitos no Brightway25

Versões verificadas em 2026-12 (ambiente de teste): `brightway25 1.1.1`, `bw2data 4.8`,
`bw2io 0.9.17`, `bw2calc 4.2.0`, `bw2analyzer 0.11.8`.

## 1. Já vêm no pacote `bw2io` (funcionam offline)

### `biosphere3`

```python
import bw2io as bi

if "biosphere3" not in bd.databases:
    bi.create_default_biosphere3()
```

- ~4.709 flows de biosphere no `bw2io 0.9.17`.
- Não depende de rede nem de login.
- Use sempre que precisar de flows elementares (emissões/recursos).

### `Mobility example` (+ método `("IPCC", "simple")`)

```python
if "Mobility example" not in bd.databases:
    bi.data.add_example_database()
```

- Importa o Excel embutido `bw2io/data/examples/sample_parameterized_database.xlsx`.
- Cria 9 atividades (unidades, carros, aço, lítio, eletricidade etc.) e o método
  `("IPCC", "simple")` com **1 CF: CO₂ com fator 1**. Esse flow `"CO2"` é uma atividade
  `type="emission"` do próprio `Mobility example` (não é um flow de `biosphere3`).
- Atividades úteis para demo:
  - `Driving an combustion car` (unidade: `kilometer`, Europa)
  - `Driving an electric car` (unidade: `kilometer`, Europa)
  - `Electricity`, `Steel`, `Combustion car`, `Electric car`, `Electric car battery`
- Exemplo de resultado: 1 km de `Driving an combustion car` → `0.1549075` kg CO₂-eq.
- Também cria o grupo de parâmetros `"Mobility exchanges"`.
- Reexecutar com `overwrite=True` (padrão) apaga e recria o banco; para idempotência
  proteja com `if "Mobility example" not in bd.databases:`.

### Métodos LCIA embutidos (`lcia_39_ecoinvent.zip`)

`bi.create_default_lcia_methods()` carrega 762 métodos (base ecoinvent 3.9, nomes como
`("CML v4.8 2016 no LT", ...)`) **sem rede**. Porém, na combinação atual
`brightway25 1.1.1` + `bw2io 0.9.17` + `bw2data 4.8`, a chamada pode falhar com:

```text
ValueError: Can't understand elementary flow identifier ['biosphere3', '<uuid>'] in data line ...
```

Causa: no atalho `create_default_lcia_methods`, `obj["input"]` vem do JSON como `list`,
mas `Method.write` aceita `tuple`. Workaround mínimo (só se precisar dos métodos
embutidos; é lento porque grava 762 métodos):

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

Para um notebook simples e rápido, prefira o demo offline com `Mobility example` e
`("IPCC", "simple")`.

### Arquivos de exemplo embutidos

```python
from bw2io.data import get_csv_example_filepath, get_xlsx_example_filepath

csv_path = get_csv_example_filepath()
xlsx_path = get_xlsx_example_filepath()
```

Também existem `bw2io.get_csv_example_filepath()` e `bw2io.get_xlsx_example_filepath()`
no topo do pacote.

## 2. Projetos públicos para download (sem login, exigem internet)

`bw2io.install_project` baixa arquivos `.tar.gz` de `https://files.brightway.dev/` e
restaura um projeto Brightway completo. Chaves públicas atuais:

| Chave | Conteúdo |
|---|---|
| `BAFU-2025-v2` | BAFU 2025 v2 + biosphere (11.747 atividades, 2.678 flows) |
| `forwast` | Banco FORWAST |
| `USEEIO-1.1` | US EEIO 1.1 |
| `regionalization-example` | Exemplo regionalizado |
| `spatiotemporal-example` | Exemplo espaço-temporal |
| `multifunctional-demo` | Exemplo multifuncional |
| `ecoinvent-3.8-biosphere` … `ecoinvent-3.12-biosphere` | Apenas flows de biosphere |

```python
import bw2data as bd
import bw2io as bi

name = bi.install_project("BAFU-2025-v2", "BAFU 2025 v2")
bd.projects.set_current(name)
print(list(bd.databases), list(bd.methods)[:5])
```

- O download fica em cache em `Path(bd.projects._base_data_dir) / "bw2io_cache_dir"`.
- `bi.install_project` retorna o nome do projeto; depois selecione-o com
  `bd.projects.set_current(nome)`.
- `bi.get_projects()` lista as chaves disponíveis (busca `projects-config.json`).
- **ecoinvent completo não é gratuito**: `bi.import_ecoinvent_release(...)` precisa de
  usuário/senha do ecoinvent. Não inclua credenciais no notebook; leia de variáveis de
  ambiente apenas se o usuário pedir explicitamente.

## 3. Outros importadores gratuitos de rede (evite em scripts simples/testes)

- `bi.useeio20()` — baixa US EEIO 2.0 do LCACOMMONS.
- `bi.exiobase_monetary(...)` — baixa EXIOBASE do Zenodo.
- `bi.SimaProCSVImporter` / `CSVImporter` / `ExcelImporter` — para arquivos fornecidos
  pelo usuário.

Para o skill, o padrão é: **offline primeiro** (`biosphere3` + `Mobility example`);
downloads públicos só se o enunciado pedir e com aviso de que precisa de rede.
