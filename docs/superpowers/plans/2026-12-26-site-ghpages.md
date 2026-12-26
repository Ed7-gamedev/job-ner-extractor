# Site no GitHub Pages: plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Publicar o Job NER Extractor no GitHub Pages com extração no navegador e modelo opcional.

**Architecture:** `web/` é a interface estática. Um Web Worker carrega o Pyodide com o pipeline Python existente (via `bridge.py`) e, sob demanda, o ONNX Runtime Web com o modelo. O FastAPI serve a mesma pasta e usa `/extract`.

**Tech Stack:** Python, Pyodide 314.0.8, onnxruntime-web 1.31.1, @huggingface/tokenizers 0.3.0, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-26-site-ghpages-design.md`

## Global Constraints

- Nenhuma mudança em `src/`.
- Nenhum arquivo versionado acima de 100 MB; partes do modelo de até 90 MB.
- Texto da vaga inserido na página só via `textContent`.
- Commits sem coautor.

## Review Focus

- Emoji antes de uma entidade: a marca cobre o trecho certo (`marks.test.mjs`).
- HTML dentro da vaga: aparece como texto (`marks.js` só devolve dados; `app.js` usa `textContent`).
- Entidade dentro de outra ("Python" em "Senior Python Developer"): as duas aparecem (`marks.test.mjs`).
- Caracteres que mudam de tamanho na normalização ("…", "½", "ﬁ"): posições iguais às do Python (`align.test.mjs`).
- Release sem modelo ou incompleta: o site publica sem o botão (`test_build_site.py`).

## Tarefas

### 1. Ponte Python
**Files:** Create `web/bridge.py`; Test `tests/test_bridge.py`
**Produces:** `normalize(text: str) -> str`; `extract(text: str, tokens_json: str | None = None) -> str`. `tokens_json` contém `pred_ids`, `probs`, `offsets`, `id2label`.
- [ ] Testes: sem tokens, só `regex`/`ontology`; com tokens de `LOCATION` em "Lisbon", a entidade sai com `source == "transformer"` e posição no texto original; threads bloqueadas não quebram.

### 2. Módulos puros da interface
**Files:** Create `web/marks.js`, `web/align.js`, `web/categories.js`; Test `tests/web/*.test.mjs`
**Produces:** `buildSegments(text, entities)`, `alignWords(text, tokenizer, maxLength)`, `groupEntities(entities)`, `formatValue(entity)`.
- [ ] Testes: emoji, aninhamento, sobreposição parcial, normalização, truncamento em 256, salário e experiência formatados.

### 3. Interface e worker
**Files:** Create `web/index.html`, `web/styles.css`, `web/app.js`, `web/engine.js`, `web/worker.js`, `web/samples.js`, `web/site-config.json`, `web/fonts/`; Modify `main.py`
- [ ] Verificação: navegador real nos dois modos, desktop e celular, com captura de tela.

### 4. Build do site
**Files:** Create `scripts/build_site.py`; Test `tests/test_build_site.py`
**Produces:** `build(out: Path, model_dir: Path | None) -> dict`
- [ ] Testes: zip contém `src/`, `config/` e ontologia; `site-config.json` indica `browser`; modelo dividido em partes que remontam o original; modelo incompleto é ignorado.

### 5. Conversão do modelo
**Files:** Create `scripts/export_onnx.py`; Test `tests/test_export_onnx.py`
**Produces:** `export(checkpoint: Path, out: Path) -> dict` com a concordância entre original e INT8.
- [ ] Teste: modelo XLM-R minúsculo e aleatório é exportado e carrega no ONNX Runtime.

### 6. CI/CD e repositório
**Files:** Create `.github/workflows/pages.yml`, `.github/workflows/model-release.yml`; Modify `.gitignore`, `README.md`
- [ ] Verificação: push na `main`, execução verde e site respondendo.
