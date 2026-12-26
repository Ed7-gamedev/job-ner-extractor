// Tokenizes text and recovers each token's position in it. The JavaScript
// tokenizer returns no offsets; the model's tokenizer splits on whitespace, so
// encoding word by word gives the same ids and keeps the positions traceable.

const META = "\u2581";
const length = (s) => Array.from(s).length;

/** For each code point of the normalized word, the original code point it came from. */
function normalizedMap(word, tokenizer) {
  const map = [];
  let normalized = "";
  Array.from(word).forEach((char, index) => {
    const raw = tokenizer.normalizer ? tokenizer.normalizer.normalize(char) : char;
    const out = raw.replace(/\s/gu, ""); // tokens never contain whitespace
    normalized += out;
    for (let i = 0; i < length(out); i++) map.push(index);
  });
  return { map, normalized };
}

function wordOffsets(word, tokens, tokenizer) {
  const pieces = tokens.map((t) => (t.startsWith(META) ? t.slice(META.length) : t));
  const { map, normalized } = normalizedMap(word, tokenizer);
  if (normalized === "" || pieces.join("") !== normalized) {
    const whole = [0, length(word)]; // characters merged: keep the whole word
    return pieces.map(() => whole);
  }
  let position = 0;
  return pieces.map((piece) => {
    const size = length(piece);
    const first = Math.min(position, map.length - 1);
    const start = map[first];
    const end = map[first + Math.max(size, 1) - 1] + 1;
    position += size;
    return [start, end];
  });
}

/**
 * @returns {{ids: number[], offsets: number[][], truncated: boolean}}
 *   offsets are [start, end) in code points; special tokens get [0, 0].
 */
export function alignWords(text, tokenizer, maxLength = 256) {
  const [bos, eos] = tokenizer.encode("").ids;
  const ids = [bos];
  const offsets = [[0, 0]];
  let cursor = 0;
  let truncated = false;

  for (const [chunk] of text.matchAll(/\S+|\s+/gu)) {
    if (chunk.trim() !== "") {
      const encoded = tokenizer.encode(chunk, { add_special_tokens: false });
      const spans = wordOffsets(chunk, encoded.tokens, tokenizer);
      for (let i = 0; i < encoded.ids.length; i++) {
        if (ids.length === maxLength - 1) {
          truncated = true;
          break;
        }
        ids.push(encoded.ids[i]);
        offsets.push([cursor + spans[i][0], cursor + spans[i][1]]);
      }
    }
    if (truncated) break;
    cursor += length(chunk);
  }
  ids.push(eos);
  offsets.push([0, 0]);
  return { ids, offsets, truncated };
}

/** Most likely label and its probability for each token. */
export function decodeLogits(logits, labelCount) {
  const predIds = [];
  const probs = [];
  for (let row = 0; row < logits.length; row += labelCount) {
    let best = 0;
    for (let i = 1; i < labelCount; i++) {
      if (logits[row + i] > logits[row + best]) best = i;
    }
    let sum = 0;
    for (let i = 0; i < labelCount; i++) sum += Math.exp(logits[row + i] - logits[row + best]);
    predIds.push(best);
    probs.push(1 / sum);
  }
  return { predIds, probs };
}
