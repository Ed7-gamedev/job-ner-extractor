from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROLES_BY_LANG = {
    "pt": [
        "Engenheiro de Software Sênior",
        "Desenvolvedor Backend Pleno",
        "Desenvolvedor Frontend",
        "Desenvolvedor Fullstack",
        "Engenheiro de Machine Learning",
        "Cientista de Dados",
        "Engenheiro DevOps",
        "Arquiteto de Soluções Cloud",
        "Desenvolvedor Mobile React Native",
        "Tech Lead Backend",
    ],
    "en": [
        "Senior Python Developer",
        "Software Engineer",
        "Backend Developer",
        "Frontend Developer",
        "Fullstack Engineer",
        "Machine Learning Engineer",
        "Data Scientist",
        "DevOps Engineer",
        "Cloud Solutions Architect",
        "Site Reliability Engineer",
    ],
    "es": [
        "Ingeniero de Software Senior",
        "Desarrollador Backend",
        "Desarrollador Frontend",
        "Desarrollador Fullstack",
        "Ingeniero de Machine Learning",
        "Científico de Datos",
        "Ingeniero DevOps",
        "Arquitecto Cloud",
    ],
    "fr": [
        "Ingénieur Logiciel Senior",
        "Développeur Backend",
        "Développeur Frontend",
        "Développeur Fullstack",
        "Ingénieur Machine Learning",
        "Data Scientist",
        "Ingénieur DevOps",
        "Architecte Cloud",
    ],
}

FRAMEWORKS = [
    "Spring Boot", "React Native", "Next.js", "Node.js", "FastAPI",
    "Django", "Angular", "Vue.js", "NestJS", ".NET Core", "PyTorch",
    "TensorFlow", "Laravel", "Flask",
]

DATABASES = [
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch",
    "DynamoDB", "SQL Server", "SQLite",
]

CLOUDS = [
    "AWS", "Azure", "Google Cloud Platform", "GCP", "Firebase",
    "AWS S3", "AWS Lambda",
]

SKILLS = [
    "Python", "TypeScript", "JavaScript", "Java", "Go", "C#", "Rust",
    "Machine Learning", "Deep Learning", "Natural Language Processing",
    "Recommendation Systems", "Docker", "Kubernetes", "CI/CD",
    "Microservices", "GraphQL", "REST API", "Git", "Terraform",
]

WORK_MODELS = {
    "pt": ["Remoto", "Híbrido", "Presencial", "Home Office"],
    "en": ["Remote", "Hybrid", "On-site", "Fully Remote"],
    "es": ["Remoto", "Híbrido", "Presencial"],
    "fr": ["Télétravail", "Hybride", "Sur site"],
}

CONTRACTS = {
    "pt": ["CLT", "PJ", "Freelance"],
    "en": ["Full-time", "Contract", "Freelance"],
    "es": ["Indefinido", "Freelance", "Full-time"],
    "fr": ["CDI", "Freelance", "CDD"],
}

EXPERIENCES = {
    "pt": ["3+ anos", "5 anos", "Sênior", "Pleno", "Júnior"],
    "en": ["3+ years", "5 years", "Senior", "Mid-level", "Junior"],
    "es": ["3+ años", "5 años", "Senior", "Semi-senior"],
    "fr": ["3+ ans", "5 ans", "Senior", "Confirmé"],
}

SALARIES = {
    "pt": ["R$ 8.500", "R$ 12.000", "R$ 15.000", "R$ 18.000", "$4,500 USD"],
    "en": ["$5,000/month", "$120,000/year", "$145,000", "£75,000", "€70,000"],
    "es": ["€45,000", "€60,000", "$3,800 USD", "€3.500/mes"],
    "fr": ["55 000 €", "70 000 €", "4 200 €/mois", "€65,000"],
}


def _assemble(segments: List[Tuple[str, str | None]]) -> Dict[str, Any]:
    text_parts: List[str] = []
    entities: List[List[Any]] = []
    cursor = 0
    for chunk, lbl in segments:
        if lbl is not None and chunk:
            entities.append([cursor, cursor + len(chunk), lbl])
        text_parts.append(chunk)
        cursor += len(chunk)
    return {"text": "".join(text_parts), "entities": entities}


def generate_humanized_samples(count: int = 300, seed: int = 2026) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    langs = ["pt", "en", "es", "fr"]
    samples: List[Dict[str, Any]] = []

    for i in range(count):
        lang = langs[i % len(langs)]
        style = rng.randint(0, 5)
        role = rng.choice(ROLES_BY_LANG[lang])
        fw1, fw2 = rng.sample(FRAMEWORKS, 2)
        db1, db2 = rng.sample(DATABASES, 2)
        cloud = rng.choice(CLOUDS)
        sk1, sk2, sk3 = rng.sample(SKILLS, 3)
        wm = rng.choice(WORK_MODELS[lang])
        ct = rng.choice(CONTRACTS[lang])
        exp = rng.choice(EXPERIENCES[lang])
        sal = rng.choice(SALARIES[lang])

        segs: List[Tuple[str, str | None]] = []

        if lang == "pt":
            if style == 0:  # Recruiter LinkedIn post
                segs = [
                    ("Olá rede! Estamos com vaga aberta para ", None), (role, "CARGO"),
                    (" (nível ", None), (exp, "EXPERIENCE"), (").\n", None),
                    ("Buscamos quem tenha domínio de ", None), (sk1, "SKILL"), (", ", None),
                    (fw1, "FRAMEWORK"), (" e banco de dados ", None), (db1, "DATABASE"), (".\n", None),
                    ("Experiência com ", None), (cloud, "CLOUD"), (" e ", None), (sk2, "SKILL"), (" conta muito.\n", None),
                    ("Modelo ", None), (wm, "WORK_MODEL"), (", contrato ", None), (ct, "CONTRACT"),
                    (" e faixa salarial de ", None), (sal, "SALARY"), (".", None),
                ]
            elif style == 1:  # Startup / small company
                segs = [
                    ("Na nossa startup estamos montando o time de produto e precisamos de um(a) ", None),
                    (role, "CARGO"), ("!\n", None),
                    ("No dia a dia usamos ", None), (fw1, "FRAMEWORK"), (", ", None), (fw2, "FRAMEWORK"),
                    (", ", None), (db1, "DATABASE"), (" e ", None), (db2, "DATABASE"),
                    (" rodando na ", None), (cloud, "CLOUD"), (".\n", None),
                    ("Se curte ", None), (sk1, "SKILL"), (" e ", None), (sk3, "SKILL"),
                    (", vem conversar! Trabalho ", None), (wm, "WORK_MODEL"), (" (", None), (ct, "CONTRACT"), (").", None),
                ]
            elif style == 2:  # Informal Slack/WhatsApp
                segs = [
                    ("Pessoal, alguém indica ", None), (role, "CARGO"), ("? ", None),
                    ("Precisa manjar de ", None), (sk1, "SKILL"), (", ", None), (fw1, "FRAMEWORK"),
                    (", ", None), (db1, "DATABASE"), (" e ", None), (cloud, "CLOUD"), (". ", None),
                    ("É ", None), (wm, "WORK_MODEL"), (" e pagam ", None), (sal, "SALARY"), (" ", None), (ct, "CONTRACT"), (".", None),
                ]
            elif style == 3:  # Technical JD with bullets
                segs = [
                    ("Vaga: ", None), (role, "CARGO"), ("\nRequisitos:\n- ", None),
                    (exp, "EXPERIENCE"), (" de experiência com ", None), (sk1, "SKILL"), (" e ", None), (sk2, "SKILL"), ("\n- ", None),
                    ("Arquitetura com ", None), (fw1, "FRAMEWORK"), (" e ", None), (db1, "DATABASE"), ("\n- ", None),
                    ("Infraestrutura em ", None), (cloud, "CLOUD"), ("\nRegime: ", None),
                    (wm, "WORK_MODEL"), (" | ", None), (ct, "CONTRACT"), (" | ", None), (sal, "SALARY"),
                ]
            else:  # Conversational / direct
                segs = [
                    ("Procuramos ", None), (role, "CARGO"), (" apaixonado(a) por ", None),
                    (sk1, "SKILL"), (" e ", None), (sk3, "SKILL"), (". ", None),
                    ("Você vai trabalhar com ", None), (fw1, "FRAMEWORK"), (", ", None), (db1, "DATABASE"),
                    (" e serviços em ", None), (cloud, "CLOUD"), (". ", None),
                    ("Regime ", None), (wm, "WORK_MODEL"), (" com salário até ", None), (sal, "SALARY"), (".", None),
                ]

        elif lang == "en":
            if style == 0:
                segs = [
                    ("We're hiring a ", None), (role, "CARGO"), (" (", None), (exp, "EXPERIENCE"),
                    (") to build scalable services using ", None), (sk1, "SKILL"), (", ", None),
                    (fw1, "FRAMEWORK"), (", and ", None), (db1, "DATABASE"), (". ", None),
                    ("Cloud stack runs on ", None), (cloud, "CLOUD"), (". ", None),
                    (wm, "WORK_MODEL"), (" | ", None), (ct, "CONTRACT"), (" | ", None), (sal, "SALARY"), (".", None),
                ]
            elif style == 1:
                segs = [
                    ("Hey folks! My team is looking for a ", None), (role, "CARGO"),
                    (" who loves ", None), (sk1, "SKILL"), (" and ", None), (sk2, "SKILL"), (".\n", None),
                    ("We use ", None), (fw1, "FRAMEWORK"), (", ", None), (fw2, "FRAMEWORK"),
                    (", ", None), (db1, "DATABASE"), (" + ", None), (db2, "DATABASE"),
                    (" on ", None), (cloud, "CLOUD"), (".\n", None),
                    ("Role is ", None), (wm, "WORK_MODEL"), (" (", None), (sal, "SALARY"), (").", None),
                ]
            elif style == 2:
                segs = [
                    ("Position: ", None), (role, "CARGO"), ("\nMust have:\n- ", None),
                    (exp, "EXPERIENCE"), (" working with ", None), (sk1, "SKILL"), ("\n- Hands-on ", None),
                    (fw1, "FRAMEWORK"), (" and ", None), (db1, "DATABASE"), ("\n- Production experience with ", None),
                    (cloud, "CLOUD"), (" and ", None), (sk3, "SKILL"), ("\nType: ", None),
                    (ct, "CONTRACT"), (" / ", None), (wm, "WORK_MODEL"),
                ]
            else:
                segs = [
                    ("Join our fast-growing startup as a ", None), (role, "CARGO"), (". ", None),
                    ("You will architect APIs in ", None), (fw1, "FRAMEWORK"), (" backed by ", None),
                    (db1, "DATABASE"), (" and deployed to ", None), (cloud, "CLOUD"), (". ", None),
                    ("Strong ", None), (sk1, "SKILL"), (" and ", None), (sk2, "SKILL"),
                    (" required. Comp: ", None), (sal, "SALARY"), (" (", None), (wm, "WORK_MODEL"), (").", None),
                ]

        elif lang == "es":
            if style % 2 == 0:
                segs = [
                    ("¡Hola! Buscamos ", None), (role, "CARGO"), (" con ", None), (exp, "EXPERIENCE"),
                    (" de experiencia en ", None), (sk1, "SKILL"), (", ", None), (fw1, "FRAMEWORK"),
                    (" y bases de datos ", None), (db1, "DATABASE"), (". ", None),
                    ("Trabajamos sobre ", None), (cloud, "CLOUD"), (" con ", None), (sk2, "SKILL"), (". ", None),
                    ("Modalidad ", None), (wm, "WORK_MODEL"), (", contrato ", None), (ct, "CONTRACT"),
                    (" y salario ", None), (sal, "SALARY"), (".", None),
                ]
            else:
                segs = [
                    ("Oportunidad laboral para ", None), (role, "CARGO"), (".\n", None),
                    ("Stack principal: ", None), (fw1, "FRAMEWORK"), (", ", None), (fw2, "FRAMEWORK"),
                    (", ", None), (db1, "DATABASE"), (" y ", None), (cloud, "CLOUD"), (".\n", None),
                    ("Valoramos conocimientos en ", None), (sk1, "SKILL"), (" y ", None), (sk3, "SKILL"),
                    (". Puesto ", None), (wm, "WORK_MODEL"), (" (", None), (sal, "SALARY"), (").", None),
                ]

        else:  # fr
            if style % 2 == 0:
                segs = [
                    ("Bonjour ! Nous recrutons un(e) ", None), (role, "CARGO"), (" (", None), (exp, "EXPERIENCE"),
                    (") pour travailler avec ", None), (sk1, "SKILL"), (", ", None), (fw1, "FRAMEWORK"),
                    (" et ", None), (db1, "DATABASE"), (". ", None),
                    ("Notre infrastructure tourne sur ", None), (cloud, "CLOUD"), (" avec ", None), (sk2, "SKILL"), (". ", None),
                    ("Poste en ", None), (wm, "WORK_MODEL"), (", ", None), (ct, "CONTRACT"),
                    (", rémunération ", None), (sal, "SALARY"), (".", None),
                ]
            else:
                segs = [
                    ("Offre d'emploi : ", None), (role, "CARGO"), (".\n", None),
                    ("Compétences attendues : ", None), (sk1, "SKILL"), (", ", None), (fw1, "FRAMEWORK"),
                    (", ", None), (db1, "DATABASE"), (" / ", None), (db2, "DATABASE"),
                    (" et déploiement sur ", None), (cloud, "CLOUD"), (".\n", None),
                    ("Mode ", None), (wm, "WORK_MODEL"), (" — ", None), (ct, "CONTRACT"),
                    (" — ", None), (sal, "SALARY"), (".", None),
                ]

        samples.append(_assemble(segs))

    return samples


def augment_dataset(dataset_path: str | Path = "dataset.json", count: int = 300, seed: int = 2026) -> Dict[str, Any]:
    path = Path(dataset_path)
    with open(path, "r", encoding="utf-8") as fh:
        existing: List[Dict[str, Any]] = json.load(fh)

    seen_hashes = {
        hashlib.sha256(" ".join(item["text"].lower().split()).encode("utf-8")).hexdigest()
        for item in existing
    }

    new_samples = generate_humanized_samples(count=count, seed=seed)
    added = 0
    for item in new_samples:
        sig = hashlib.sha256(" ".join(item["text"].lower().split()).encode("utf-8")).hexdigest()
        if sig in seen_hashes:
            continue
        seen_hashes.add(sig)
        existing.append(item)
        added += 1

    with open(path, "w", encoding="utf-8") as fh:
        json.dump(existing, fh, ensure_ascii=False, indent=2)

    return {"total_jobs": len(existing), "added_humanized": added}


if __name__ == "__main__":
    res = augment_dataset("dataset.json", count=300)
    print(json.dumps(res, indent=2, ensure_ascii=False))
