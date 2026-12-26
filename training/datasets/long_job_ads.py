from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Any, Dict, List, Tuple

from training.datasets.augment_humanized import (
    CLOUDS,
    CONTRACTS,
    DATABASES,
    EXPERIENCES,
    FRAMEWORKS,
    ROLES_BY_LANG,
    SALARIES,
    SKILLS,
    WORK_MODELS,
    _assemble,
)


def generate_long_job_ads(count: int = 400, seed: int = 4040) -> List[Dict[str, Any]]:
    """Generate realistic multi-section job posting advertisements (400-850 chars) in PT, EN, ES, FR."""
    rng = random.Random(seed)
    langs = ["pt", "en", "es", "fr"]
    ads: List[Dict[str, Any]] = []

    for i in range(count):
        lang = langs[i % len(langs)]
        role = rng.choice(ROLES_BY_LANG[lang])
        fw1, fw2 = rng.sample(FRAMEWORKS, 2)
        db1, db2 = rng.sample(DATABASES, 2)
        cloud1, cloud2 = rng.sample(CLOUDS, 2)
        sk1, sk2, sk3, sk4 = rng.sample(SKILLS, 4)
        wm = rng.choice(WORK_MODELS[lang])
        ct = rng.choice(CONTRACTS[lang])
        exp = rng.choice(EXPERIENCES[lang])
        sal = rng.choice(SALARIES[lang])

        if lang == "pt":
            segs: List[Tuple[str, str | None]] = [
                ("Sobre a vaga:\n", None),
                ("Estamos em busca de um(a) ", None), (role, "CARGO"),
                (" para integrar nosso time de engenharia e participar diretamente da evolução de produtos digitais de alta escala.\n\n", None),
                ("Responsabilidades:\n", None),
                ("- Projetar e manter serviços escaláveis utilizando ", None), (sk1, "SKILL"), (" e ", None), (fw1, "FRAMEWORK"), (".\n", None),
                ("- Trabalhar na modelagem e otimização de consultas em ", None), (db1, "DATABASE"), (" e ", None), (db2, "DATABASE"), (".\n", None),
                ("- Colaborar com o time de produto aplicando boas práticas de ", None), (sk2, "SKILL"), (" e revisão de código.\n\n", None),
                ("Requisitos:\n", None),
                ("- Experiência ", None), (exp, "EXPERIENCE"), (" com desenvolvimento em ", None), (sk1, "SKILL"), (" e ", None), (fw1, "FRAMEWORK"), (".\n", None),
                ("- Vivência prática com ", None), (cloud1, "CLOUD"), (" e ", None), (sk3, "SKILL"), (".\n\n", None),
                ("Diferenciais:\n", None),
                ("- Conhecimentos em ", None), (fw2, "FRAMEWORK"), (", ", None), (cloud2, "CLOUD"), (" e ", None), (sk4, "SKILL"), (".\n\n", None),
                ("Condições:\n", None),
                ("Modelo de trabalho ", None), (wm, "WORK_MODEL"), (", contratação ", None), (ct, "CONTRACT"),
                (" e remuneração na faixa de ", None), (sal, "SALARY"), (" + benefícios completos.", None),
            ]
        elif lang == "en":
            segs = [
                ("About the Role:\n", None),
                ("We are seeking a motivated ", None), (role, "CARGO"),
                (" to join our distributed engineering organization and help build reliable, customer-facing platforms.\n\n", None),
                ("Responsibilities:\n", None),
                ("- Design, build, and maintain production APIs using ", None), (sk1, "SKILL"), (" and ", None), (fw1, "FRAMEWORK"), (".\n", None),
                ("- Manage data pipelines and optimize storage across ", None), (db1, "DATABASE"), (" and ", None), (db2, "DATABASE"), (".\n", None),
                ("- Champion automated testing, ", None), (sk2, "SKILL"), (", and observability best practices.\n\n", None),
                ("Requirements:\n", None),
                ("- ", None), (exp, "EXPERIENCE"), (" of hands-on experience with ", None), (sk1, "SKILL"), (" and ", None), (fw1, "FRAMEWORK"), (".\n", None),
                ("- Proven track record deploying workloads on ", None), (cloud1, "CLOUD"), (" using ", None), (sk3, "SKILL"), (".\n\n", None),
                ("Nice to Have:\n", None),
                ("- Familiarity with ", None), (fw2, "FRAMEWORK"), (", ", None), (cloud2, "CLOUD"), (", or ", None), (sk4, "SKILL"), (".\n\n", None),
                ("Compensation & Setup:\n", None),
                (wm, "WORK_MODEL"), (" | ", None), (ct, "CONTRACT"), (" | Base salary ", None), (sal, "SALARY"), (" plus equity and health benefits.", None),
            ]
        elif lang == "es":
            segs = [
                ("Descripción del puesto:\n", None),
                ("En nuestro equipo de tecnología buscamos un(a) ", None), (role, "CARGO"),
                (" para liderar el desarrollo de nuevas funcionalidades y mejorar la arquitectura de nuestros servicios.\n\n", None),
                ("Funciones principales:\n", None),
                ("- Desarrollar aplicaciones robustas con ", None), (sk1, "SKILL"), (" y ", None), (fw1, "FRAMEWORK"), (".\n", None),
                ("- Administrar y optimizar bases de datos en ", None), (db1, "DATABASE"), (" y ", None), (db2, "DATABASE"), (".\n", None),
                ("- Aplicar prácticas de ", None), (sk2, "SKILL"), (" junto al equipo de producto.\n\n", None),
                ("Requisitos:\n", None),
                ("- Experiencia ", None), (exp, "EXPERIENCE"), (" en ", None), (sk1, "SKILL"), (", ", None), (fw1, "FRAMEWORK"), (" y ", None), (cloud1, "CLOUD"), (".\n", None),
                ("- Conocimientos sólidos en ", None), (sk3, "SKILL"), (".\n\n", None),
                ("Valoramos:\n", None),
                ("- Experiencia previa con ", None), (fw2, "FRAMEWORK"), (", ", None), (cloud2, "CLOUD"), (" y ", None), (sk4, "SKILL"), (".\n\n", None),
                ("Ofrecemos:\n", None),
                ("Modalidad ", None), (wm, "WORK_MODEL"), (", contrato ", None), (ct, "CONTRACT"),
                (" y salario competitivo de ", None), (sal, "SALARY"), (".", None),
            ]
        else:  # fr
            segs = [
                ("À propos du poste :\n", None),
                ("Nous recherchons un(e) ", None), (role, "CARGO"),
                (" pour rejoindre notre équipe d'ingénierie et contribuer au développement de notre plateforme cloud.\n\n", None),
                ("Missions principales :\n", None),
                ("- Concevoir et maintenir des services fiables avec ", None), (sk1, "SKILL"), (" et ", None), (fw1, "FRAMEWORK"), (".\n", None),
                ("- Optimiser les performances des bases de données ", None), (db1, "DATABASE"), (" et ", None), (db2, "DATABASE"), (".\n", None),
                ("- Mettre en place des pratiques de ", None), (sk2, "SKILL"), (" et d'intégration continue.\n\n", None),
                ("Profil recherché :\n", None),
                ("- Expérience ", None), (exp, "EXPERIENCE"), (" avec ", None), (sk1, "SKILL"), (", ", None), (fw1, "FRAMEWORK"), (" et ", None), (cloud1, "CLOUD"), (".\n", None),
                ("- Maîtrise de ", None), (sk3, "SKILL"), (".\n\n", None),
                ("Atouts appréciés :\n", None),
                ("- Connaissance de ", None), (fw2, "FRAMEWORK"), (", ", None), (cloud2, "CLOUD"), (" ou ", None), (sk4, "SKILL"), (".\n\n", None),
                ("Conditions :\n", None),
                ("Mode ", None), (wm, "WORK_MODEL"), (" | Contrat ", None), (ct, "CONTRACT"),
                (" | Rémunération ", None), (sal, "SALARY"), (" selon profil.", None),
            ]

        ads.append(_assemble(segs))

    return ads


def append_long_ads(dataset_path: str | Path = "dataset.json", count: int = 400) -> Dict[str, Any]:
    path = Path(dataset_path)
    with open(path, "r", encoding="utf-8") as fh:
        existing: List[Dict[str, Any]] = json.load(fh)

    seen_hashes = {
        hashlib.sha256(" ".join(item["text"].lower().split()).encode("utf-8")).hexdigest()
        for item in existing
    }

    added = 0
    lengths: List[int] = []
    for ad in generate_long_job_ads(count=count):
        sig = hashlib.sha256(" ".join(ad["text"].lower().split()).encode("utf-8")).hexdigest()
        if sig in seen_hashes:
            continue
        seen_hashes.add(sig)
        existing.append(ad)
        lengths.append(len(ad["text"]))
        added += 1

    with open(path, "w", encoding="utf-8") as fh:
        json.dump(existing, fh, ensure_ascii=False, indent=2)

    return {
        "total_jobs": len(existing),
        "added_long_ads": added,
        "avg_new_ad_length": round(sum(lengths) / len(lengths), 1) if lengths else 0,
    }


if __name__ == "__main__":
    print(json.dumps(append_long_ads("dataset.json", count=400), indent=2, ensure_ascii=False))
