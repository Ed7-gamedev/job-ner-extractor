// Runs the Python pipeline (Pyodide) and, when asked, the transformer
// (ONNX Runtime Web) away from the page's main thread.
import { alignWords, decodeLogits } from "./align.js";

const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const ORT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/";
const TOKENIZERS = "https://cdn.jsdelivr.net/npm/@huggingface/tokenizers@0.3.0/+esm";
const CACHE_PREFIX = "job-ner-model-";

let bridge;
let modelInfo;
let model = null;

async function fetchOk(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Falha ao baixar ${url} (${response.status}).`);
  return response;
}

async function init({ model: info }) {
  modelInfo = info;
  const [{ loadPyodide }, archive] = await Promise.all([
    import(`${PYODIDE}pyodide.mjs`),
    fetchOk("pipeline.zip").then((r) => r.arrayBuffer()),
  ]);
  const pyodide = await loadPyodide({ indexURL: PYODIDE, packages: ["numpy", "pydantic", "pyyaml"] });
  pyodide.unpackArchive(archive, "zip", { extractDir: "/app" });
  pyodide.runPython("import os, sys; os.chdir('/app'); sys.path.insert(0, '/app')");
  bridge = pyodide.pyimport("bridge");
  bridge.normalize("");
}

const cacheName = () => `${CACHE_PREFIX}${modelInfo.version}`;

async function openCache() {
  try {
    for (const name of await caches.keys()) {
      if (name.startsWith(CACHE_PREFIX) && name !== cacheName()) await caches.delete(name);
    }
    return await caches.open(cacheName());
  } catch {
    return null; // private windows may refuse storage: download without caching
  }
}

async function isModelCached() {
  if (!modelInfo) return false;
  const cache = await openCache();
  if (!cache) return false;
  const found = await Promise.all(modelInfo.parts.map((part) => cache.match(part)));
  return found.every(Boolean);
}

async function downloadModel(onProgress) {
  const cache = await openCache();
  const bytes = new Uint8Array(modelInfo.bytes);
  let offset = 0;
  for (const part of modelInfo.parts) {
    const cached = await cache?.match(part);
    const response = cached ?? (await fetchOk(part));
    const start = offset;
    const reader = response.body.getReader();
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      if (offset + value.length > bytes.length) throw new Error("O modelo baixado está corrompido. Recarregue a página.");
      bytes.set(value, offset);
      offset += value.length;
      onProgress(offset / bytes.length);
    }
    if (!cached && cache) await cache.put(part, new Response(bytes.slice(start, offset))).catch(() => {});
  }
  if (offset !== bytes.length) throw new Error("O download do modelo ficou incompleto. Tente de novo.");
  return bytes;
}

async function enableModel(_, onProgress) {
  if (model) return;
  const json = (url) => fetchOk(url).then((r) => r.json());
  const [ort, { Tokenizer }, tokenizerJson, tokenizerConfig, config, bytes] = await Promise.all([
    import(`${ORT}ort.wasm.min.mjs`),
    import(TOKENIZERS),
    json(modelInfo.tokenizer),
    json(modelInfo.tokenizerConfig),
    json(modelInfo.config),
    downloadModel(onProgress),
  ]);
  ort.env.wasm.wasmPaths = ORT;
  ort.env.wasm.numThreads = 1; // Pages cannot send the headers threads require
  let session;
  try {
    session = await ort.InferenceSession.create(bytes, { executionProviders: ["wasm"] });
  } catch (error) {
    console.error(error);
    throw new Error("O modelo não coube na memória deste dispositivo.");
  }
  model = { ort, session, tokenizer: new Tokenizer(tokenizerJson, tokenizerConfig), id2label: config.id2label };
}

async function predict(text) {
  const { ort, session, tokenizer, id2label } = model;
  const { ids, offsets, truncated } = alignWords(text, tokenizer, modelInfo.maxLength);
  const tensor = (values) => new ort.Tensor("int64", BigInt64Array.from(values, BigInt), [1, ids.length]);
  const { logits } = await session.run({ input_ids: tensor(ids), attention_mask: tensor(ids.map(() => 1)) });
  const { predIds, probs } = decodeLogits(logits.data, logits.dims[2]);
  return { tokens: { pred_ids: predIds, probs, offsets, id2label }, truncated };
}

async function extract({ text, useModel }) {
  if (!useModel || !model || !text.trim()) return JSON.parse(bridge.extract(text));
  const { tokens, truncated } = await predict(bridge.normalize(text));
  const result = JSON.parse(bridge.extract(text, JSON.stringify(tokens)));
  result.metadata.truncated = truncated;
  return result;
}

const handlers = { init, isModelCached, enableModel, extract };

self.onmessage = async ({ data }) => {
  const { id, type, ...payload } = data;
  let lastPercent = -1;
  const onProgress = (fraction) => {
    const percent = Math.floor(fraction * 100);
    if (percent !== lastPercent) self.postMessage({ id, progress: fraction });
    lastPercent = percent;
  };
  try {
    self.postMessage({ id, result: await handlers[type](payload, onProgress) });
  } catch (error) {
    console.error(error);
    self.postMessage({ id, error: error.message || String(error) });
  }
};
