// Turns entities into nested text segments. Entity offsets count code points
// (Python strings), so the text is split by code point, not UTF-16 unit.

/**
 * @returns {Array<string | {entity: number, children: Array}>}
 */
export function buildSegments(text, entities) {
  const chars = Array.from(text);
  const root = { start: 0, end: chars.length, children: [] };
  const stack = [root];

  const order = entities
    .map((entity, index) => ({ index, start: entity.start, end: entity.end }))
    .filter((e) => e.start >= 0 && e.end <= chars.length && e.start < e.end)
    .sort((a, b) => a.start - b.start || b.end - a.end);

  for (const { index, start, end } of order) {
    while (stack.at(-1).end <= start) stack.pop();
    const parent = stack.at(-1);
    if (end > parent.end) continue; // crosses another mark: cannot be nested
    const node = { entity: index, start, end, children: [] };
    parent.children.push(node);
    stack.push(node);
  }

  const render = (node) => {
    const out = [];
    let cursor = node.start;
    const pushText = (to) => {
      if (to > cursor) out.push(chars.slice(cursor, to).join(""));
    };
    for (const child of node.children) {
      pushText(child.start);
      out.push({ entity: child.entity, children: render(child) });
      cursor = child.end;
    }
    pushText(node.end);
    return out;
  };
  return render(root);
}
