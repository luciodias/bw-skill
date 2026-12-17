# Marimo + PEP 723 + testes

## Estrutura de um notebook Marimo em arquivo único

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
    _ = data_dir  # dependência explícita: garante BRIGHTWAY2_DIR definido antes do import
    import bw2data as bd
    import bw2io as bi

    return bd, bi


if __name__ == "__main__":
    app.run()
```

Pontos importantes:

- O bloco `# /// script ... # ///` precisa ser o **primeiro conteúdo do arquivo**.
- Cada célula é uma função `@app.cell` que recebe como parâmetros os nomes de variáveis
  de outras células e retorna uma tupla com os nomes que deseja expor.
- Para forçar dependência de uma variável sem usá-la, faça `_ = variavel` dentro da célula
  (e inclua o nome na assinatura).
- Nomeie a função como `_()` quando a célula não recebe variáveis.
- Não coloque código executável no topo do arquivo além de `import marimo`,
  `__generated_with` e `app = marimo.App(...)`.
- Células de markdown: `@app.cell(hide_code=True)` com `mo.md("""...""")` e
  `return`.
- Widgets reativos: `mo.ui.dropdown`, `mo.ui.number`, `mo.ui.slider`, `mo.ui.text`,
  `mo.ui.checkbox`, `mo.ui.button`/`mo.ui.run_button`, `mo.ui.table`.
- Layout: `mo.vstack([...])`, `mo.hstack([...])`, `mo.stat(...)`,
  `mo.ui.tabs({...})`, `mo.accordion({...})`.
- Guardas: `mo.stop(condicao, mo.md("Mensagem"))` interrompe a célula sem erro.
- Para tabelas use `pandas.DataFrame` (ou `mo.ui.table(df)` para interativo).

## Widgets com atividades Brightway

```python
@app.cell
def _(bd, mo):
    candidates = sorted(bd.Database("Mobility example"), key=lambda a: a["name"])
    picker = mo.ui.dropdown(
        options={f"{a['name']} ({a.get('unit') or ''})": a for a in candidates},
        value="Driving an combustion car (kilometer)",
        label="Atividade",
    )
    amount = mo.ui.number(value=1.0, start=0.0, step=0.1, label="Quantidade")
    mo.vstack([picker, amount])
    return amount, picker
```

O valor selecionado é `picker.value` (o próprio objeto `Activity`); o número é
`amount.value`.

## PEP 723

- `requires-python`: use `">=3.11,<3.13"` para Brightway25 (testado em 3.12).
- `dependencies`: sempre inclua `brightway25`; `marimo`; `pandas` se usar DataFrames;
  `plotly` só se for realmente usar gráficos (evite dependências desnecessárias).
- Fixe `brightway25==1.1.1` ou uma faixa compatível quando precisar reprodutibilidade.
- Para executar o notebook diretamente como app:
  `uv run examples/mobility_lca.py` (o bloco `if __name__ == "__main__": app.run()`
  inicia o servidor).
- Para abrir no editor com ambiente isolado:
  `uv run --with marimo marimo edit --sandbox examples/mobility_lca.py`
  ou simplesmente `marimo edit --sandbox examples/mobility_lca.py` (requer `uv`).

## Testes recomendados

1. **Sintaxe/estilo Marimo**: `marimo check notebook.py` (sem `--strict` se houver
   apenas avisos informativos).
2. **Execução headless**: `marimo export html notebook.py -o /tmp/out.html` em diretório
   temporário e com `BRIGHTWAY2_DIR` temporário; verifique que o HTML foi gerado e contém
   o resultado esperado (ex.: `0.1549`).
3. **Metadados PEP 723**: verifique que o arquivo começa com `# /// script` e contém
   `brightway25` nas dependências.
4. **Sem poluir o ambiente**: rode os testes com `BRIGHTWAY2_DIR` apontando para
   `tmp_path / ".brightway"`; nunca use o diretório padrão do usuário.
5. **Teste com `pytest` como script PEP 723** (também funciona via `pytest` se o ambiente
   tiver as dependências):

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
from pathlib import Path
import subprocess
import sys

def test_exemplo_executa(tmp_path):
    notebook = Path(__file__).parent / "exemplo.py"
    out = tmp_path / "out.html"
    subprocess.run(
        [sys.executable, "-m", "marimo", "export", "html", str(notebook), "-o", str(out)],
        check=True,
        cwd=tmp_path,
        env={**__import__("os").environ, "BRIGHTWAY2_DIR": str(tmp_path / ".brightway")},
    )
    assert out.is_file()

if __name__ == "__main__":
    sys.exit(__import__("pytest").main([__file__, "-v"]))
```

Comandos úteis:

```bash
uv run tests/test_skill.py                 # executa o teste PEP 723 com pytest
uv run --with pytest pytest tests/         # alternativa se quiser coletar com pytest
marimo check examples/mobility_lca.py
marimo export html examples/mobility_lca.py -o /tmp/mobility.html
```
