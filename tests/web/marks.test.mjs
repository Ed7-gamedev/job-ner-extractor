import test from "node:test";
import assert from "node:assert/strict";
import { buildSegments } from "../../web/marks.js";

const at = (text, word, extra = {}) => {
  const start = Array.from(text.slice(0, text.indexOf(word))).length;
  return { start, end: start + Array.from(word).length, ...extra };
};
const flat = (nodes) => nodes.map((n) => (typeof n === "string" ? n : flat(n.children))).join("");

test("emoji before an entity does not shift the mark", () => {
  const text = "🚀👩‍💻 Vaga Python";
  const segments = buildSegments(text, [at(text, "Python")]);
  assert.deepEqual(segments, ["🚀👩‍💻 Vaga ", { entity: 0, children: ["Python"] }]);
});

test("an entity inside another is nested, whatever the input order", () => {
  const text = "Senior Python Developer now";
  const entities = [at(text, "Python"), at(text, "Senior Python Developer")];
  assert.deepEqual(buildSegments(text, entities), [
    { entity: 1, children: ["Senior ", { entity: 0, children: ["Python"] }, " Developer"] },
    " now",
  ]);
});

test("crossing or out-of-range entities are skipped without losing text", () => {
  const text = "abcdef";
  const entities = [{ start: 0, end: 4 }, { start: 2, end: 6 }, { start: 5, end: 99 }, { start: 3, end: 3 }];
  const segments = buildSegments(text, entities);
  assert.equal(flat(segments), text);
  assert.equal(segments.filter((s) => typeof s !== "string").length, 1);
});

test("markup in the job post stays plain text", () => {
  const text = "<img src=x onerror=alert(1)> Python";
  assert.equal(buildSegments(text, [at(text, "Python")])[0], "<img src=x onerror=alert(1)> ");
});
