import test from "node:test";
import assert from "node:assert/strict";
import { formatValue, groupEntities, groupOf } from "../../web/categories.js";

const salary = (normalized) => formatValue({ label: "SALARY", text: "raw", normalized });

test("salary is written in the reader's format", () => {
  assert.equal(salary({ currency: "BRL", period: null, value: 12000 }), "R$ 12.000");
  assert.equal(salary({ currency: "USD", period: "MONTH", value: 5000 }), "US$ 5.000 por mês");
  assert.equal(salary({ currency: "EUR", period: "YEAR", min: 40000, max: 55000 }), "€ 40.000 a € 55.000 por ano");
  assert.equal(salary({ currency: null, period: null, value: 10 }), "10");
  assert.equal(salary({ currency: "BRL", period: null, raw: "a combinar" }), "a combinar");
});

test("experience keeps 'or more' and ranges", () => {
  const exp = (text, normalized) => formatValue({ label: "EXPERIENCE", text, normalized });
  assert.equal(exp("5+ years", { value: 5, min: 5, max: null }), "5 anos ou mais");
  assert.equal(exp("3-5 anos", { min: 3, max: 5 }), "3 a 5 anos");
  assert.equal(exp("1 ano", { value: 1, min: 1, max: null }), "1 ano");
});

test("repeated values share one row and keep every occurrence", () => {
  const entity = (source) => ({ label: "PROGRAMMING_LANGUAGE", normalized: "Python", text: "Python", source });
  const [group] = groupEntities([entity("ontology"), entity("transformer"), entity("ontology")]);
  assert.equal(group.id, "tecnologia");
  assert.deepEqual(group.rows[0].entities, [0, 1, 2]);
  assert.deepEqual(group.rows[0].sources, ["dicionário", "modelo"]);
});

test("unknown labels still appear", () => {
  assert.equal(groupOf("NEW_LABEL"), "contexto");
});
