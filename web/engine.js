// One interface for the two ways of running the extractor: the local FastAPI
// server, or everything inside the browser (GitHub Pages).

class ServerEngine {
  model = { kind: "server", available: false, enabled: false };

  ready() {
    return Promise.resolve();
  }

  async extract(text) {
    const response = await fetch("extract", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    if (!response.ok) throw new Error(`O servidor respondeu com erro ${response.status}.`);
    const result = await response.json();
    this.model.enabled = (result.metadata?.models_used ?? []).length > 0;
    return result;
  }
}

class BrowserEngine {
  #worker = new Worker(new URL("./worker.js", import.meta.url), { type: "module" });
  #pending = new Map();
  #nextId = 0;
  #ready;

  constructor(config) {
    this.model = {
      kind: "browser",
      available: Boolean(config.model),
      enabled: false,
      bytes: config.model?.bytes ?? 0,
    };
    this.#worker.onmessage = ({ data }) => {
      const call = this.#pending.get(data.id);
      if (!call) return;
      if (data.progress !== undefined) return call.onProgress?.(data.progress);
      this.#pending.delete(data.id);
      if (data.error) call.reject(new Error(data.error));
      else call.resolve(data.result);
    };
    this.#worker.onerror = (event) => {
      event.preventDefault();
      const error = new Error("O extrator não pôde ser carregado. Verifique a conexão e recarregue a página.");
      for (const call of this.#pending.values()) call.reject(error);
      this.#pending.clear();
    };
    this.#ready = this.#call("init", { model: config.model ?? null });
    this.#ready.catch(() => {});
  }

  #call(type, payload = {}, onProgress) {
    const id = this.#nextId++;
    return new Promise((resolve, reject) => {
      this.#pending.set(id, { resolve, reject, onProgress });
      this.#worker.postMessage({ id, type, ...payload });
    });
  }

  ready() {
    return this.#ready;
  }

  async isModelCached() {
    return this.model.available && this.#call("isModelCached");
  }

  async enableModel(onProgress) {
    await this.#ready;
    await this.#call("enableModel", {}, onProgress);
    this.model.enabled = true;
  }

  async extract(text) {
    await this.#ready;
    return this.#call("extract", { text, useModel: this.model.enabled });
  }
}

export async function createEngine() {
  const response = await fetch("site-config.json");
  const config = await response.json();
  return config.engine === "browser" ? new BrowserEngine(config) : new ServerEngine();
}
