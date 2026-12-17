# Skill local: Brightway25 + Marimo

Skill para agentes de código (OpenCode) escreverem notebooks **Marimo** em
**arquivo único** com **Brightway25**, priorizando **bancos de dados gratuitos**
(`biosphere3`, `Mobility example`) e usando **PEP 723** + **testes headless**.

A skill é descoberta automaticamente pelo OpenCode por estar em
`.opencode/skills/brightway25-marimo/SKILL.md`.

## Estrutura

```text
.opencode/skills/brightway25-marimo/
├── SKILL.md                      # instruções principais da skill
├── references/
│   ├── free-databases.md         # bancos gratuitos embutidos e projetos públicos
│   ├── api-cheatsheet.md         # API verificada do Brightway25
│   └── marimo-and-testing.md     # padrões Marimo, PEP 723 e testes
├── examples/
│   └── mobility_lca.py           # notebook Marimo completo, PEP 723, offline
└── tests/
    └── test_skill.py             # testes PEP 723 (marimo check + export headless)
```

## Uso rápido

```bash
# rodar os testes (cria ambiente isolado via PEP 723)
uv run .opencode/skills/brightway25-marimo/tests/test_skill.py

# abrir o exemplo no Marimo
uv run --with marimo marimo edit --sandbox \
  .opencode/skills/brightway25-marimo/examples/mobility_lca.py

# validar o notebook
uv run --with marimo marimo check \
  .opencode/skills/brightway25-marimo/examples/mobility_lca.py
```

O exemplo usa somente dados embutidos no `bw2io` e calcula 1 km de
`Driving an combustion car` com `("IPCC", "simple")` → `0.1549075 kg CO₂-eq`.
Nenhum download ou login é necessário; o diretório de dados fica em
`BRIGHTWAY2_DIR` (ou `./.brightway` quando não definido).

> Neste ambiente local (Termux/proot), o `uv` não detectou sozinho o Python 3.12
> gerenciado; se ocorrer o erro `No interpreter found for Python >=3.11, <3.13`,
> passe o interpretador explicitamente:
>
> ```bash
> uv run --python /root/.local/share/uv/python/cpython-3.12.16-linux-aarch64-gnu/bin/python3.12 \
>   .opencode/skills/brightway25-marimo/tests/test_skill.py
> ```

## O que a skill cobre

- Regras para gerar um único `.py` Marimo com PEP 723 no topo e Python 3.11–3.12.
- `BRIGHTWAY2_DIR` local definido **antes** de importar `bw2data`.
- Setup idempotente com `biosphere3` + `Mobility example` (offline) e
  `bw2io.install_project` para projetos públicos sem login (`BAFU-2025-v2`,
  `forwast`, `USEEIO-1.1`, exemplos).
- Aviso sobre ecoinvent (exige login) e sobre a falha conhecida de
  `bi.bw2setup()` na stack atual, com workaround para os métodos LCIA embutidos.
- API essencial: projetos, bancos, atividades, exchanges, métodos, `LCA`,
  `MultiLCA` e `ContributionAnalysis`.
- Padrões Marimo (`mo.ui.*`, `mo.stop`, células, dependências) e testes com
  `marimo check` + `marimo export html` em diretório temporário.
