import { createEngine } from "./engine.js";
import { buildSegments } from "./marks.js";
import { groupEntities, groupOf, languageName } from "./categories.js";
import { SAMPLES } from "./samples.js";

const $ = (id) => document.getElementById(id);
const input = $("job-text");
const marked = $("marked");
const status = $("status");
const DRAW_TIME = 900; // the whole text is marked in under a second

const engineStart = createEngine();
let engine;
let result = null;
let request = 0; // only the newest extraction may update the page

const create = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};

function setStatus(message, isError = false) {
  status.textContent = message;
  status.classList.toggle("error", isError);
}

function fitInput() {
  input.style.height = "auto";
  input.style.height = `${input.scrollHeight}px`;
}

/* ---------- Sheet ---------- */

function showEditor() {
  marked.hidden = true;
  input.hidden = false;
  $("edit").hidden = true;
  $("extract").hidden = false;
  fitInput();
}

function showMarked(text, entities) {
  let order = 0;
  const step = Math.min(70, DRAW_TIME / Math.max(entities.length, 1));
  const render = (segments) =>
    segments.map((segment) => {
      if (typeof segment === "string") return segment;
      const mark = create("mark");
      mark.dataset.entity = segment.entity;
      mark.dataset.group = groupOf(entities[segment.entity].label);
      mark.style.setProperty("--delay", `${Math.round(order++ * step)}ms`);
      mark.append(...render(segment.children));
      return mark;
    });
  marked.replaceChildren(...render(buildSegments(text, entities)));
  marked.classList.remove("focused");
  marked.classList.add("drawing");
  input.hidden = true;
  marked.hidden = false;
  $("extract").hidden = true;
  $("edit").hidden = false;
}

/* ---------- Card ---------- */

function renderCard() {
  const body = $("card-body");
  const entities = result?.entities ?? [];
  $("copy").hidden = entities.length === 0;
  $("language").textContent = result ? languageName(result.language) : "";

  if (entities.length === 0) {
    const message = result
      ? "Nada foi reconhecido neste texto. Vagas com cargo, tecnologias ou salário funcionam melhor."
      : "Extraia os dados de uma vaga para preencher a ficha.";
    body.replaceChildren(create("p", { className: "empty", textContent: message }));
    return;
  }

  body.replaceChildren(
    ...groupEntities(entities).map((group) => {
      const swatch = create("span", { className: "swatch", textContent: group.title });
      swatch.dataset.group = group.id;
      const rows = group.rows.map((row) => {
        const button = create(
          "button",
          { type: "button", className: "row" },
          create("strong", { textContent: row.value }),
          create("span", { textContent: `${row.label}, por ${row.sources.join(" e ")}` }),
        );
        button.setAttribute("aria-pressed", "false");
        button.dataset.entities = row.entities.join(" ");
        return create("li", {}, button);
      });
      return create("div", { className: "group" }, create("h3", {}, swatch), create("ul", {}, ...rows));
    }),
  );
}

/* ---------- Linking card and sheet ---------- */

const rowOf = (entity) =>
  [...document.querySelectorAll(".row")].find((row) => row.dataset.entities.split(" ").includes(String(entity)));
const pinnedRow = () => document.querySelector('.row[aria-pressed="true"]');

function highlight(row) {
  const active = new Set(row ? row.dataset.entities.split(" ") : []);
  marked.classList.toggle("focused", active.size > 0);
  marked.classList.remove("drawing");
  for (const mark of marked.querySelectorAll("mark")) {
    mark.classList.toggle("active", active.has(mark.dataset.entity));
  }
}

function pin(row) {
  const next = row === pinnedRow() ? null : row;
  for (const other of document.querySelectorAll(".row")) other.setAttribute("aria-pressed", String(other === next));
  highlight(next);
  return next;
}

const reveal = (node) => node?.scrollIntoView({ block: "nearest", behavior: "auto" });

$("card-body").addEventListener("click", (event) => {
  const row = event.target.closest(".row");
  if (row && pin(row) && !marked.hidden) reveal(marked.querySelector("mark.active"));
});
$("card-body").addEventListener("pointerover", (event) => {
  const row = event.target.closest(".row");
  if (row && event.pointerType === "mouse") highlight(row);
});
$("card-body").addEventListener("pointerleave", () => highlight(pinnedRow()));
marked.addEventListener("click", (event) => {
  const mark = event.target.closest("mark");
  if (!mark) return pinnedRow() && pin(pinnedRow());
  const row = rowOf(mark.dataset.entity);
  if (row) reveal(pin(row));
});

/* ---------- Extraction ---------- */

function summary(entities, metadata) {
  const count = entities.length === 1 ? "1 trecho marcado." : `${entities.length} trechos marcados.`;
  return metadata?.truncated ? `${count} O modelo leu só o começo deste texto, que é longo.` : count;
}

async function extract() {
  const text = input.value;
  if (!text.trim()) {
    setStatus("Cole o texto de uma vaga para extrair os dados.", true);
    input.focus();
    return;
  }
  const current = ++request;
  $("extract").disabled = true;
  setStatus("Extraindo…");
  try {
    engine = await engineStart;
    const response = await engine.extract(text);
    if (current !== request) return;
    result = response;
    if (result.entities.length > 0) showMarked(text, result.entities);
    renderCard();
    renderModel();
    setStatus(result.entities.length > 0 ? summary(result.entities, result.metadata) : "");
  } catch (error) {
    if (current !== request) return;
    console.error(error);
    setStatus(`Não foi possível extrair os dados. ${error.message}`, true);
  } finally {
    if (current === request) $("extract").disabled = false;
  }
}

function replaceText(text) {
  request++; // drop any extraction still running for the previous text
  $("extract").disabled = false;
  input.value = text;
  result = null;
  showEditor();
  renderCard();
  setStatus("");
}

/* ---------- Model ---------- */

const megabytes = (bytes) => `${Math.round(bytes / 1e6)} MB`;

function renderModel(cached = false) {
  const { model } = engine;
  const fromModel = (result?.entities ?? []).filter((e) => e.source === "transformer").length;
  const contribution = !result
    ? ""
    : fromModel === 0
      ? " Nesta vaga, tudo veio de regras e dicionário."
      : ` Nesta vaga, ${fromModel === 1 ? "1 trecho veio" : `${fromModel} trechos vieram`} dele.`;
  const button = $("model-button");
  $("model").hidden = false;
  button.hidden = true;

  if (model.enabled) {
    $("model-text").textContent = `Modelo de linguagem ligado.${contribution}`;
  } else if (model.available) {
    $("model-text").textContent =
      "A extração usa regras e um dicionário. O modelo de linguagem é opcional e roda no seu navegador: o texto não sai daqui.";
    button.textContent = cached ? "Ligar modelo" : `Baixar e ligar modelo (${megabytes(model.bytes)})`;
    button.hidden = false;
  } else if (model.kind === "browser") {
    $("model-text").textContent = "A extração usa regras e um dicionário e roda no seu navegador: o texto não sai daqui.";
  } else {
    $("model").hidden = true;
  }
}

async function enableModel() {
  const button = $("model-button");
  const progress = $("model-progress");
  button.disabled = true;
  progress.value = 0;
  progress.hidden = false;
  $("model-text").textContent = "Baixando o modelo…";
  try {
    await engine.enableModel((fraction) => {
      progress.value = fraction;
      if (fraction >= 1) $("model-text").textContent = "Ligando o modelo…";
    });
    renderModel();
    if (result) await extract();
  } catch (error) {
    console.error(error);
    renderModel();
    $("model-text").textContent = `O modelo não foi ligado. ${error.message} Regras e dicionário continuam funcionando.`;
  } finally {
    button.disabled = false;
    progress.hidden = true;
  }
}

/* ---------- Start ---------- */

$("extract").addEventListener("click", extract);
$("edit").addEventListener("click", () => {
  showEditor();
  setStatus("");
  input.focus();
});
$("clear").addEventListener("click", () => {
  replaceText("");
  input.focus();
});
$("copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(JSON.stringify(result, null, 2));
    $("copy").textContent = "JSON copiado";
  } catch {
    $("copy").textContent = "O navegador bloqueou a cópia";
  }
  setTimeout(() => ($("copy").textContent = "Copiar JSON"), 2000);
});
$("model-button").addEventListener("click", enableModel);
input.addEventListener("input", fitInput);
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) extract();
});
window.addEventListener("resize", () => input.hidden || fitInput());

$("samples").append(
  ...SAMPLES.map(({ language, text }) => {
    const button = create("button", { type: "button", textContent: language });
    button.addEventListener("click", () => {
      replaceText(text);
      extract();
    });
    return button;
  }),
);

async function start() {
  input.value = SAMPLES[0].text;
  fitInput();
  document.fonts?.ready.then(() => input.hidden || fitInput());
  renderCard();
  setStatus("Preparando o extrator…");
  $("extract").disabled = true;
  try {
    engine = await engineStart;
    renderModel();
    await engine.ready();
    $("extract").disabled = false;
    if (input.value === SAMPLES[0].text && !result && request === 0) await extract();
    else if (request === 0) setStatus("");
    if (engine.model.available && !engine.model.enabled && (await engine.isModelCached())) renderModel(true);
  } catch (error) {
    console.error(error);
    setStatus(`Não foi possível iniciar o extrator. ${error.message}`, true);
  }
}

start();
