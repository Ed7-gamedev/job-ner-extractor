import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { Tokenizer } from "@huggingface/tokenizers";
import { alignWords, decodeLogits } from "../../web/align.js";

// Minimal tokenizer with the same structure as XLM-RoBERTa's.
const vocab = ["<s>", "<pad>", "</s>", "<unk>", "▁", "▁Py", "thon", "▁Va", "ga", "...", "1⁄2", ":", "a", "b"];
const tokenizer = new Tokenizer(
  {
    normalizer: { type: "NFKC" },
    pre_tokenizer: {
      type: "Sequence",
      pretokenizers: [
        { type: "WhitespaceSplit" },
        { type: "Metaspace", replacement: "▁", prepend_scheme: "always", split: true },
      ],
    },
    model: { type: "Unigram", unk_id: 3, vocab: vocab.map((v, i) => [v, i < 4 ? 0 : -1 - i / 100]) },
    post_processor: {
      type: "TemplateProcessing",
      single: [{ SpecialToken: { id: "<s>" } }, { Sequence: { id: "A" } }, { SpecialToken: { id: "</s>" } }],
      pair: [],
      special_tokens: { "<s>": { id: "<s>", ids: [0], tokens: ["<s>"] }, "</s>": { id: "</s>", ids: [2], tokens: ["</s>"] } },
    },
    decoder: null,
    added_tokens: [],
  },
  { unk_token: "<unk>" },
);
const spans = (text, result) => result.offsets.map(([s, e]) => Array.from(text).slice(s, e).join(""));

test("each token points at its own characters", () => {
  const text = "Vaga:  Python";
  const result = alignWords(text, tokenizer);
  assert.deepEqual(result.ids, tokenizer.encode(text).ids);
  assert.deepEqual(spans(text, result), ["", "Va", "ga", ":", "Py", "thon", ""]);
});

test("characters that grow when normalized map back to the original one", () => {
  const text = "½… Vaga";
  const result = alignWords(text, tokenizer);
  assert.deepEqual(result.ids, tokenizer.encode(text).ids);
  assert.deepEqual(result.offsets.at(-3), [3, 5]);
  assert.ok(result.offsets.every(([s, e]) => s >= 0 && e <= Array.from(text).length));
});

test("emoji count as one character, as in Python", () => {
  const result = alignWords("🚀 Python", tokenizer);
  assert.deepEqual(result.offsets.slice(-3), [[2, 4], [4, 8], [0, 0]]);
});

test("long text is cut at the model limit and reported", () => {
  const long = alignWords("a ".repeat(400), tokenizer, 256);
  assert.equal(long.ids.length, 256);
  assert.equal(long.ids.at(-1), 2);
  assert.equal(long.truncated, true);
  assert.equal(alignWords("a", tokenizer, 256).truncated, false);
});

test("logits become label and probability", () => {
  const { predIds, probs } = decodeLogits(Float32Array.from([0, Math.log(3), 5, 5]), 2);
  assert.deepEqual(predIds, [1, 0]);
  assert.ok(Math.abs(probs[0] - 0.75) < 1e-6 && Math.abs(probs[1] - 0.5) < 1e-6);
});

// Exact comparison with the Python tokenizer, when the real one is available.
const reference = process.env.TOKENIZER_REFERENCE;
test("matches the Python offsets of the real tokenizer", { skip: !reference }, () => {
  const { dir, cases } = JSON.parse(fs.readFileSync(reference, "utf8"));
  const read = (name) => JSON.parse(fs.readFileSync(`${dir}/${name}`, "utf8"));
  const real = new Tokenizer(read("tokenizer.json"), read("tokenizer_config.json"));
  for (const c of cases) {
    const result = alignWords(c.text, real);
    assert.deepEqual(result.ids, c.ids, c.text);
    assert.deepEqual(result.offsets, c.offsets, c.text);
  }
});
