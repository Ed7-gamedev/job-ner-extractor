from __future__ import annotations

import hashlib
import json
import random
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Multiword & dotted canonical terms to fix/capture cleanly
MULTIWORD_FIXES: List[Tuple[str, str]] = [
    ("Natural Language Processing", "SKILL"),
    ("Recommendation Systems", "SKILL"),
    ("Machine Learning", "SKILL"),
    ("Deep Learning", "SKILL"),
    ("Phoenix Framework", "FRAMEWORK"),
    ("Spring Boot", "FRAMEWORK"),
    ("React Native", "FRAMEWORK"),
    ("React Router", "FRAMEWORK"),
    (".NET Core", "FRAMEWORK"),
    (".NET MAUI", "FRAMEWORK"),
    (".NET 6", "FRAMEWORK"),
    (".NET 8", "FRAMEWORK"),
    ("Node.js", "FRAMEWORK"),
    ("Next.js", "FRAMEWORK"),
    ("Vue.js", "FRAMEWORK"),
    ("Nuxt.js", "FRAMEWORK"),
    ("NestJS", "FRAMEWORK"),
    ("FastAPI", "FRAMEWORK"),
    ("Django", "FRAMEWORK"),
    ("Elixir", "SKILL"),
    ("Kotlin", "SKILL"),
    ("TypeScript", "SKILL"),
    ("JavaScript", "SKILL"),
    ("Python", "SKILL"),
    ("PostgreSQL", "DATABASE"),
    ("MongoDB", "DATABASE"),
    ("MySQL", "DATABASE"),
    ("Redis", "DATABASE"),
]

ROLE_PATTERNS = [
    re.compile(
        r"\b(?:Senior|Sênior|Pleno|Junior|Júnior|Lead|Principal|Staff|Tech Lead)?\s*"
        r"(?:Fullstack|Full-Stack|Backend|Back-End|Frontend|Front-End|Mobile|Software|DevOps|QA Automation|Data|Machine Learning|Cloud)\s+"
        r"(?:Developer|Engineer|SDET|Architect|Scientist|Analyst|Desenvolvedor(?:a)?|Engenheiro(?:a)?)"
        r"(?:\s+(?:Android|iOS|Frontend|Backend|Python|Java|React|Node\.js|Sênior|Senior|Pleno|Junior|Júnior))?\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:Desenvolvedor(?:a)?|Engenheiro(?:a)?|Arquiteto(?:a)?)\s+(?:de\s+)?(?:Software|Sistemas|Machine Learning|Dados|Soluções|Elixir|Python|Java|Backend|Frontend|Fullstack)(?:\s+(?:Sênior|Pleno|Júnior))?\b",
        re.IGNORECASE,
    ),
    re.compile(r"\bUX/UI Designer(?:\s+Mobile)?\b", re.IGNORECASE),
]


def _expand_salary_span(text: str, s: int, e: int) -> Tuple[int, int]:
    """Fix truncated leading digits and trailing punctuation in SALARY spans."""
    while s > 0 and (text[s - 1].isdigit() or text[s - 1] in "€$R"):
        if text[s - 1] == "R" and text[s : s + 1] != "$":
            break
        s -= 1
    while e > s and text[e - 1] in " .,;":
        e -= 1
    return s, e


def fix_existing_annotations(item: Dict[str, Any]) -> Dict[str, Any]:
    text = item["text"]
    raw_ents = item.get("entities", [])
    fixed: List[Tuple[int, int, str]] = []

    for s, e, lbl in raw_ents:
        if s < 0 or e > len(text) or s >= e:
            continue
        if lbl == "SALARY":
            s, e = _expand_salary_span(text, s, e)
            if s < e:
                fixed.append((s, e, "SALARY"))
            continue

        span = text[s:e]
        # Skip broken fragments like "js" inside "Next.js"/"Node.js" or "Node" before ".js"
        if span.lower() == "js" and s >= 2 and text[s - 1] == ".":
            continue
        if span.lower() == "node" and text[e : e + 3].lower() == ".js":
            continue

        # Trim stray punctuation
        while s < e and text[s] in " .,;:()[]{}":
            s += 1
        while e > s and text[e - 1] in " .,;:()[]{}":
            e -= 1
        if s < e:
            fixed.append((s, e, lbl))

    # Add/upgrade multiword roles & technologies
    candidates: List[Tuple[int, int, str]] = []
    for pat in ROLE_PATTERNS:
        for m in pat.finditer(text):
            rs, re_ = m.start(), m.end()
            while rs < re_ and text[rs].isspace():
                rs += 1
            while re_ > rs and text[re_ - 1].isspace():
                re_ -= 1
            if rs < re_:
                candidates.append((rs, re_, "CARGO"))

    for term, lbl in MULTIWORD_FIXES:
        for m in re.finditer(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text):
            candidates.append((m.start(), m.end(), lbl))

    # Merge preferring longer spans and CARGO > SKILL/FRAMEWORK on overlap
    priority = {"SALARY": 10, "CARGO": 9, "FRAMEWORK": 8, "DATABASE": 8, "CLOUD": 8, "SKILL": 7, "EXPERIENCE": 6, "WORK_MODEL": 5, "CONTRACT": 5}
    all_ents = candidates + fixed
    all_ents.sort(key=lambda x: (x[0], -(x[1] - x[0]), -priority.get(x[2], 0)))

    resolved: List[Tuple[int, int, str]] = []
    for s, e, lbl in all_ents:
        if any(not (e <= rs or s >= re_) for rs, re_, _ in resolved):
            continue
        resolved.append((s, e, lbl))

    resolved.sort(key=lambda x: x[0])
    return {"text": text, "entities": [[s, e, lbl] for s, e, lbl in resolved]}


def _is_telegraphic(text: str) -> bool:
    """Detect artificial period-separated keyword lists."""
    parts = [p.strip() for p in text.split(".") if p.strip()]
    return len(parts) >= 5 and sum(1 for p in parts if len(p.split()) <= 3) >= 4


def _build_text_with_entities(segments: List[Tuple[str, str | None]]) -> Dict[str, Any]:
    """Assemble text from (chunk_text, optional_label) pairs and compute exact offsets."""
    text_parts: List[str] = []
    entities: List[List[Any]] = []
    cursor = 0
    for chunk, lbl in segments:
        if lbl is not None and chunk:
            entities.append([cursor, cursor + len(chunk), lbl])
        text_parts.append(chunk)
        cursor += len(chunk)
    return {"text": "".join(text_parts), "entities": entities}


def _humanize_telegraphic(item: Dict[str, Any], rng: random.Random, idx: int) -> Dict[str, Any]:
    text = item["text"]
    ents = item["entities"]
    by_lbl: Dict[str, List[str]] = {}
    for s, e, lbl in ents:
        by_lbl.setdefault(lbl, []).append(text[s:e])

    role = by_lbl.get("CARGO", ["Software Developer"])[0]
    techs: List[Tuple[str, str]] = []
    for lbl in ("FRAMEWORK", "DATABASE", "CLOUD", "SKILL"):
        for val in by_lbl.get(lbl, []):
            if val.lower() not in {t[0].lower() for t in techs}:
                techs.append((val, lbl))

    work_model = by_lbl.get("WORK_MODEL", [None])[0]
    salary = by_lbl.get("SALARY", [None])[0]
    exp = by_lbl.get("EXPERIENCE", [None])[0]
    contract = by_lbl.get("CONTRACT", [None])[0]

    # Choose language & style deterministically-varied across PT, EN, ES, FR
    lang_choice = ["pt", "en", "es", "fr"][idx % 4]
    style = idx % 5

    def join_techs(items: List[Tuple[str, str]], conj: str) -> List[Tuple[str, str | None]]:
        segs: List[Tuple[str, str | None]] = []
        for i, (val, lbl) in enumerate(items):
            if i > 0:
                segs.append((f" {conj} " if i == len(items) - 1 else ", ", None))
            segs.append((val, lbl))
        return segs

    segs: List[Tuple[str, str | None]] = []
    if lang_choice == "pt":
        if style == 0:
            segs.extend([("Estamos contratando ", None), (role, "CARGO")])
            if exp:
                segs.extend([(" (", None), (exp, "EXPERIENCE"), (")", None)])
            if techs:
                segs.append((" para atuar com ", None))
                segs.extend(join_techs(techs, "e"))
            segs.append((".", None))
            if work_model:
                segs.extend([(" Modelo de trabalho ", None), (work_model, "WORK_MODEL"), (".", None)])
            if contract:
                segs.extend([(" Contratação ", None), (contract, "CONTRACT"), (".", None)])
            if salary:
                segs.extend([(" Remuneração: ", None), (salary, "SALARY"), (".", None)])
        else:
            segs.extend([("Oportunidade para ", None), (role, "CARGO"), (" em equipe de produto! ", None)])
            if techs:
                segs.append(("Buscamos vivência prática em ", None))
                segs.extend(join_techs(techs, "e"))
                segs.append((". ", None))
            if work_model:
                segs.extend([("Formato ", None), (work_model, "WORK_MODEL")])
                if salary:
                    segs.extend([(" com salário de ", None), (salary, "SALARY")])
                segs.append((".", None))
            elif salary:
                segs.extend([("Faixa salarial: ", None), (salary, "SALARY"), (".", None)])
    elif lang_choice == "en":
        if style in (0, 2):
            segs.extend([("We are looking for a ", None), (role, "CARGO")])
            if techs:
                segs.append((" experienced in ", None))
                segs.extend(join_techs(techs, "and"))
            segs.append((" to join our engineering team.", None))
            if work_model:
                segs.extend([(" This is a ", None), (work_model, "WORK_MODEL"), (" position.", None)])
            if salary:
                segs.extend([(" Compensation around ", None), (salary, "SALARY"), (".", None)])
        else:
            segs.extend([("Hiring now: ", None), (role, "CARGO"), ("! ", None)])
            if techs:
                segs.append(("Core stack includes ", None))
                segs.extend(join_techs(techs, "and"))
                segs.append((". ", None))
            if work_model:
                segs.extend([("Work mode: ", None), (work_model, "WORK_MODEL"), (". ", None)])
            if salary:
                segs.extend([("Offer: ", None), (salary, "SALARY"), (".", None)])
    elif lang_choice == "es":
        segs.extend([("Buscamos ", None), (role, "CARGO")])
        if techs:
            segs.append((" con experiencia en ", None))
            segs.extend(join_techs(techs, "y"))
        segs.append((" para unirse a nuestro equipo.", None))
        if work_model:
            segs.extend([(" Modalidad ", None), (work_model, "WORK_MODEL"), (".", None)])
        if salary:
            segs.extend([(" Salario ofrecido: ", None), (salary, "SALARY"), (".", None)])
    else:  # fr
        segs.extend([("Nous recrutons un(e) ", None), (role, "CARGO")])
        if techs:
            segs.append((" maîtrisant ", None))
            segs.extend(join_techs(techs, "et"))
        segs.append((" pour renforcer notre équipe technique.", None))
        if work_model:
            segs.extend([(" Poste en mode ", None), (work_model, "WORK_MODEL"), (".", None)])
        if salary:
            segs.extend([(" Rémunération : ", None), (salary, "SALARY"), (".", None)])

    return _build_text_with_entities(segs)


def process_dataset(input_path: str | Path, output_path: str | Path, backup_path: str | Path) -> Dict[str, Any]:
    with open(input_path, "r", encoding="utf-8") as fh:
        raw_data = json.load(fh)

    Path(backup_path).parent.mkdir(parents=True, exist_ok=True)
    with open(backup_path, "w", encoding="utf-8") as fh:
        json.dump(raw_data, fh, ensure_ascii=False, indent=2)

    rng = random.Random(42)
    cleaned: List[Dict[str, Any]] = []
    seen_hashes: set[str] = set()
    humanized_count = 0

    for idx, item in enumerate(raw_data):
        fixed = fix_existing_annotations(item)
        if _is_telegraphic(fixed["text"]):
            fixed = _humanize_telegraphic(fixed, rng, idx)
            humanized_count += 1

        sig = hashlib.sha256(" ".join(fixed["text"].lower().split()).encode("utf-8")).hexdigest()
        if sig in seen_hashes:
            continue
        seen_hashes.add(sig)
        cleaned.append(fixed)

    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(cleaned, fh, ensure_ascii=False, indent=2)

    return {
        "original_jobs": len(raw_data),
        "cleaned_jobs": len(cleaned),
        "humanized_jobs": humanized_count,
        "deduplicated_removed": len(raw_data) - len(cleaned),
    }


if __name__ == "__main__":
    summary = process_dataset(
        "dataset.json",
        "dataset.json",
        "training/datasets/raw/dataset_v1_backup.json",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
