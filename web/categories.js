// How each label is grouped, named and written in the interface.

export const GROUPS = [
  { id: "cargo", title: "Cargo", labels: ["ROLE"] },
  {
    id: "tecnologia",
    title: "Tecnologias e habilidades",
    labels: ["PROGRAMMING_LANGUAGE", "FRAMEWORK", "DATABASE", "CLOUD_PLATFORM", "TOOL", "SKILL"],
  },
  { id: "condicao", title: "Condições", labels: ["SALARY", "CURRENCY", "WORK_MODEL", "CONTRACT"] },
  { id: "perfil", title: "Perfil pedido", labels: ["EXPERIENCE", "EDUCATION", "CERTIFICATION"] },
  { id: "contexto", title: "Empresa e contato", labels: ["LOCATION", "INDUSTRY", "EMAIL", "PHONE", "DATE"] },
];

const LABELS = {
  ROLE: "Cargo",
  PROGRAMMING_LANGUAGE: "Linguagem",
  FRAMEWORK: "Framework",
  DATABASE: "Banco de dados",
  CLOUD_PLATFORM: "Nuvem",
  TOOL: "Ferramenta",
  SKILL: "Habilidade",
  SALARY: "Salário",
  CURRENCY: "Moeda",
  WORK_MODEL: "Local de trabalho",
  CONTRACT: "Contrato",
  EXPERIENCE: "Experiência",
  EDUCATION: "Formação",
  CERTIFICATION: "Certificação",
  LOCATION: "Cidade ou país",
  INDUSTRY: "Setor",
  EMAIL: "E-mail",
  PHONE: "Telefone",
  DATE: "Data",
};

const SOURCES = {
  regex: "regra",
  ontology: "dicionário",
  semantic: "similaridade",
  transformer: "modelo",
  spacy: "modelo",
};

const LANGUAGES = { pt: "Português", en: "Inglês", es: "Espanhol", fr: "Francês" };
const PERIODS = { MONTH: "por mês", YEAR: "por ano", HOUR: "por hora" };

export const labelName = (label) => LABELS[label] ?? label;
export const sourceName = (source) => SOURCES[source] ?? source;
export const languageName = (code) => LANGUAGES[code] ?? "Idioma não identificado";
export const groupOf = (label) => GROUPS.find((g) => g.labels.includes(label))?.id ?? "contexto";

function formatSalary(value) {
  const money = (n) => {
    if (!value.currency) return n.toLocaleString("pt-BR");
    return n.toLocaleString("pt-BR", {
      style: "currency",
      currency: value.currency,
      minimumFractionDigits: Number.isInteger(n) ? 0 : 2,
    });
  };
  if (value.raw) return value.raw;
  const amount = value.value != null ? money(value.value) : `${money(value.min)} a ${money(value.max)}`;
  return value.period ? `${amount} ${PERIODS[value.period] ?? ""}`.trim() : amount;
}

function formatExperience(value, text) {
  if (value.max != null) return `${value.min} a ${value.max} anos`;
  if (value.value == null) return text;
  const years = `${value.value} ${value.value === 1 ? "ano" : "anos"}`;
  return text.includes("+") ? `${years} ou mais` : years;
}

export function formatValue(entity) {
  const value = entity.normalized;
  if (value === null || typeof value !== "object") return String(value ?? entity.text);
  if (entity.label === "SALARY") return formatSalary(value).replace(/\u00a0/g, " ");
  if (entity.label === "EXPERIENCE") return formatExperience(value, entity.text);
  return entity.text;
}

/** Rows for the card: repeated values are merged and keep every occurrence. */
export function groupEntities(entities) {
  return GROUPS.map((group) => {
    const rows = new Map();
    entities.forEach((entity, index) => {
      if (groupOf(entity.label) !== group.id) return;
      const value = formatValue(entity);
      const key = `${entity.label}|${value.toLowerCase()}`;
      const row = rows.get(key);
      if (row) {
        row.entities.push(index);
        if (!row.sources.includes(sourceName(entity.source))) row.sources.push(sourceName(entity.source));
      } else {
        rows.set(key, {
          value,
          label: labelName(entity.label),
          sources: [sourceName(entity.source)],
          entities: [index],
        });
      }
    });
    return { ...group, rows: [...rows.values()] };
  }).filter((group) => group.rows.length > 0);
}
