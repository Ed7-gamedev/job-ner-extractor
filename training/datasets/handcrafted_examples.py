from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Array explícito de frases humanas reais (PT, EN, ES, FR) com as respetivas entidades
HANDCRAFTED_EXAMPLES: List[Tuple[str, List[Tuple[str, str]]]] = [
    # --- PORTUGUÊS ---
    (
        "Oi pessoal! Alguém conhece um Desenvolvedor Backend Pleno livre para começar esse mês? A stack principal é Python com FastAPI, PostgreSQL e deploy na AWS. Regime Remoto, contrato PJ pagando R$ 11.500.",
        [
            ("Desenvolvedor Backend Pleno", "CARGO"),
            ("Python", "SKILL"),
            ("FastAPI", "FRAMEWORK"),
            ("PostgreSQL", "DATABASE"),
            ("AWS", "CLOUD"),
            ("Remoto", "WORK_MODEL"),
            ("PJ", "CONTRACT"),
            ("R$ 11.500", "SALARY"),
        ],
    ),
    (
        "Estamos reforçando o time de dados aqui na fintech e abrimos vaga para Engenheiro de Machine Learning. Precisamos de experiência sólida em Deep Learning, Natural Language Processing, PyTorch e Google Cloud Platform. Trabalho Híbrido em São Paulo, CLT com salário de R$ 16.000.",
        [
            ("Engenheiro de Machine Learning", "CARGO"),
            ("Deep Learning", "SKILL"),
            ("Natural Language Processing", "SKILL"),
            ("PyTorch", "FRAMEWORK"),
            ("Google Cloud Platform", "CLOUD"),
            ("Híbrido", "WORK_MODEL"),
            ("CLT", "CONTRACT"),
            ("R$ 16.000", "SALARY"),
        ],
    ),
    (
        "Procurando Engenheiro de Software Sênior para liderar a migração do nosso monólito para Microservices. Trabalhamos bastante com Java, Spring Boot, Redis, MongoDB e Kubernetes na Azure. Formato Home Office.",
        [
            ("Engenheiro de Software Sênior", "CARGO"),
            ("Microservices", "SKILL"),
            ("Java", "SKILL"),
            ("Spring Boot", "FRAMEWORK"),
            ("Redis", "DATABASE"),
            ("MongoDB", "DATABASE"),
            ("Kubernetes", "SKILL"),
            ("Azure", "CLOUD"),
            ("Home Office", "WORK_MODEL"),
        ],
    ),
    (
        "Vaga urgente para Desenvolvedor Mobile React Native! Se você tem 3+ anos criando apps com TypeScript, GraphQL e Firebase, manda seu GitHub. Contratação Freelance, 100% Remoto, R$ 9.000/mês.",
        [
            ("Desenvolvedor Mobile React Native", "CARGO"),
            ("3+ anos", "EXPERIENCE"),
            ("TypeScript", "SKILL"),
            ("GraphQL", "SKILL"),
            ("Firebase", "CLOUD"),
            ("Freelance", "CONTRACT"),
            ("Remoto", "WORK_MODEL"),
            ("R$ 9.000/mês", "SALARY"),
        ],
    ),
    (
        "Galera, abriu uma oportunidade muito boa para Cientista de Dados no setor de varejo. O foco é Recommendation Systems usando Python, TensorFlow, SQL Server e Elasticsearch. Regime Híbrido, CLT, faixa de R$ 14.000.",
        [
            ("Cientista de Dados", "CARGO"),
            ("Recommendation Systems", "SKILL"),
            ("Python", "SKILL"),
            ("TensorFlow", "FRAMEWORK"),
            ("SQL Server", "DATABASE"),
            ("Elasticsearch", "DATABASE"),
            ("Híbrido", "WORK_MODEL"),
            ("CLT", "CONTRACT"),
            ("R$ 14.000", "SALARY"),
        ],
    ),
    (
        "Nosso squad de plataforma busca Engenheiro DevOps com vivência em Terraform, Docker, CI/CD e AWS S3. Ambiente descontraído, Presencial em Curitiba, R$ 10.500.",
        [
            ("Engenheiro DevOps", "CARGO"),
            ("Terraform", "SKILL"),
            ("Docker", "SKILL"),
            ("CI/CD", "SKILL"),
            ("AWS S3", "CLOUD"),
            ("Presencial", "WORK_MODEL"),
            ("R$ 10.500", "SALARY"),
        ],
    ),
    (
        "Precisamos de um Desenvolvedor Fullstack que mande bem tanto no frontend com Next.js e React quanto no backend em Node.js e MySQL. Vaga Remoto, PJ, $4,000 USD.",
        [
            ("Desenvolvedor Fullstack", "CARGO"),
            ("Next.js", "FRAMEWORK"),
            ("Node.js", "FRAMEWORK"),
            ("MySQL", "DATABASE"),
            ("Remoto", "WORK_MODEL"),
            ("PJ", "CONTRACT"),
            ("$4,000 USD", "SALARY"),
        ],
    ),
    (
        "Estamos contratando Desenvolvedor Frontend Júnior para evoluir nosso painel administrativo em Vue.js, TypeScript e REST API. Trabalho Híbrido, CLT, salário R$ 4.800.",
        [
            ("Desenvolvedor Frontend", "CARGO"),
            ("Júnior", "EXPERIENCE"),
            ("Vue.js", "FRAMEWORK"),
            ("TypeScript", "SKILL"),
            ("REST API", "SKILL"),
            ("Híbrido", "WORK_MODEL"),
            ("CLT", "CONTRACT"),
            ("R$ 4.800", "SALARY"),
        ],
    ),
    # --- ENGLISH ---
    (
        "Hey everyone, my team is hiring a Senior Python Developer! You'll build high-throughput APIs with Django, PostgreSQL, and Redis deployed on AWS. Fully Remote role paying around $135,000/year.",
        [
            ("Senior Python Developer", "CARGO"),
            ("Django", "FRAMEWORK"),
            ("PostgreSQL", "DATABASE"),
            ("Redis", "DATABASE"),
            ("AWS", "CLOUD"),
            ("Fully Remote", "WORK_MODEL"),
            ("$135,000/year", "SALARY"),
        ],
    ),
    (
        "We're looking for a Staff Software Engineer to help scale our distributed search infrastructure. Strong Go, Rust, Elasticsearch, and Kubernetes on Google Cloud Platform are key. Full-time, Hybrid, $165,000.",
        [
            ("Software Engineer", "CARGO"),
            ("Go", "SKILL"),
            ("Rust", "SKILL"),
            ("Elasticsearch", "DATABASE"),
            ("Kubernetes", "SKILL"),
            ("Google Cloud Platform", "CLOUD"),
            ("Full-time", "CONTRACT"),
            ("Hybrid", "WORK_MODEL"),
            ("$165,000", "SALARY"),
        ],
    ),
    (
        "Startup in fintech looking for a Backend Developer (3+ years) comfortable with C#, .NET Core, SQL Server, and Azure. We offer a Contract or Full-time setup, Remote, $6,000/month.",
        [
            ("Backend Developer", "CARGO"),
            ("3+ years", "EXPERIENCE"),
            ("C#", "SKILL"),
            (".NET Core", "FRAMEWORK"),
            ("SQL Server", "DATABASE"),
            ("Azure", "CLOUD"),
            ("Contract", "CONTRACT"),
            ("Full-time", "CONTRACT"),
            ("Remote", "WORK_MODEL"),
            ("$6,000/month", "SALARY"),
        ],
    ),
    (
        "Join our applied AI group as a Machine Learning Engineer! You will work on Recommendation Systems and Natural Language Processing using PyTorch, FastAPI, and DynamoDB on AWS. On-site in London, £85,000.",
        [
            ("Machine Learning Engineer", "CARGO"),
            ("Recommendation Systems", "SKILL"),
            ("Natural Language Processing", "SKILL"),
            ("PyTorch", "FRAMEWORK"),
            ("FastAPI", "FRAMEWORK"),
            ("DynamoDB", "DATABASE"),
            ("AWS", "CLOUD"),
            ("On-site", "WORK_MODEL"),
            ("£85,000", "SALARY"),
        ],
    ),
    (
        "Quick shoutout: we need a Frontend Developer who loves React Native, TypeScript, and GraphQL. Freelance gig for 6 months, Remote, $5,200/month.",
        [
            ("Frontend Developer", "CARGO"),
            ("React Native", "FRAMEWORK"),
            ("TypeScript", "SKILL"),
            ("GraphQL", "SKILL"),
            ("Freelance", "CONTRACT"),
            ("Remote", "WORK_MODEL"),
            ("$5,200/month", "SALARY"),
        ],
    ),
    (
        "Our platform team needs a Site Reliability Engineer with 5 years of production experience in Terraform, Docker, Git, CI/CD, and GCP. Hybrid role, Full-time, €78,000.",
        [
            ("Site Reliability Engineer", "CARGO"),
            ("5 years", "EXPERIENCE"),
            ("Terraform", "SKILL"),
            ("Docker", "SKILL"),
            ("Git", "SKILL"),
            ("CI/CD", "SKILL"),
            ("GCP", "CLOUD"),
            ("Hybrid", "WORK_MODEL"),
            ("Full-time", "CONTRACT"),
            ("€78,000", "SALARY"),
        ],
    ),
    # --- ESPAÑOL ---
    (
        "¡Hola! Estamos buscando un Desarrollador Backend con experiencia en Java, Spring Boot, PostgreSQL y Docker. El proyecto corre en AWS y la modalidad es Remoto, contrato Indefinido, €48,000.",
        [
            ("Desarrollador Backend", "CARGO"),
            ("Java", "SKILL"),
            ("Spring Boot", "FRAMEWORK"),
            ("PostgreSQL", "DATABASE"),
            ("Docker", "SKILL"),
            ("AWS", "CLOUD"),
            ("Remoto", "WORK_MODEL"),
            ("Indefinido", "CONTRACT"),
            ("€48,000", "SALARY"),
        ],
    ),
    (
        "Buscamos Ingeniero de Machine Learning (Senior) para proyectos de Deep Learning y Natural Language Processing. Stack: Python, TensorFlow, MongoDB y Google Cloud Platform. Trabajo Híbrido en Madrid, €62,000.",
        [
            ("Ingeniero de Machine Learning", "CARGO"),
            ("Senior", "EXPERIENCE"),
            ("Deep Learning", "SKILL"),
            ("Natural Language Processing", "SKILL"),
            ("Python", "SKILL"),
            ("TensorFlow", "FRAMEWORK"),
            ("MongoDB", "DATABASE"),
            ("Google Cloud Platform", "CLOUD"),
            ("Híbrido", "WORK_MODEL"),
            ("€62,000", "SALARY"),
        ],
    ),
    (
        "¿Alguien disponible para un puesto de Desarrollador Fullstack? Usamos Angular, NestJS, MySQL y Redis sobre Azure. Contrato Freelance, 100% Remoto, $3,900 USD.",
        [
            ("Desarrollador Fullstack", "CARGO"),
            ("Angular", "FRAMEWORK"),
            ("NestJS", "FRAMEWORK"),
            ("MySQL", "DATABASE"),
            ("Redis", "DATABASE"),
            ("Azure", "CLOUD"),
            ("Freelance", "CONTRACT"),
            ("Remoto", "WORK_MODEL"),
            ("$3,900 USD", "SALARY"),
        ],
    ),
    (
        "Oportunidad para Ingeniero DevOps con 3+ años manejando Kubernetes, Terraform, CI/CD y AWS Lambda. Modalidad Presencial en Barcelona, Full-time, €55,000.",
        [
            ("Ingeniero DevOps", "CARGO"),
            ("3+ años", "EXPERIENCE"),
            ("Kubernetes", "SKILL"),
            ("Terraform", "SKILL"),
            ("CI/CD", "SKILL"),
            ("AWS Lambda", "CLOUD"),
            ("Presencial", "WORK_MODEL"),
            ("Full-time", "CONTRACT"),
            ("€55,000", "SALARY"),
        ],
    ),
    # --- FRANÇAIS ---
    (
        "Bonjour à tous ! Nous recherchons un Développeur Fullstack maîtrisant TypeScript, Next.js, Node.js et PostgreSQL, avec déploiement sur AWS. Poste en Télétravail, CDI, 58 000 €.",
        [
            ("Développeur Fullstack", "CARGO"),
            ("TypeScript", "SKILL"),
            ("Next.js", "FRAMEWORK"),
            ("Node.js", "FRAMEWORK"),
            ("PostgreSQL", "DATABASE"),
            ("AWS", "CLOUD"),
            ("Télétravail", "WORK_MODEL"),
            ("CDI", "CONTRACT"),
            ("58 000 €", "SALARY"),
        ],
    ),
    (
        "Notre équipe IA recrute un Ingénieur Machine Learning (5 ans d'expérience) pour concevoir des Recommendation Systems avec Python, PyTorch, Elasticsearch et Google Cloud Platform. Mode Hybride à Paris, 72 000 €.",
        [
            ("Ingénieur Machine Learning", "CARGO"),
            ("5 ans", "EXPERIENCE"),
            ("Recommendation Systems", "SKILL"),
            ("Python", "SKILL"),
            ("PyTorch", "FRAMEWORK"),
            ("Elasticsearch", "DATABASE"),
            ("Google Cloud Platform", "CLOUD"),
            ("Hybride", "WORK_MODEL"),
            ("72 000 €", "SALARY"),
        ],
    ),
    (
        "Mission Freelance pour un Développeur Backend PHP / Laravel avec bonne maîtrise de MySQL, Redis et Docker. Démarrage immédiat en Télétravail, 4 500 €/mois.",
        [
            ("Freelance", "CONTRACT"),
            ("Développeur Backend", "CARGO"),
            ("Laravel", "FRAMEWORK"),
            ("MySQL", "DATABASE"),
            ("Redis", "DATABASE"),
            ("Docker", "SKILL"),
            ("Télétravail", "WORK_MODEL"),
            ("4 500 €/mois", "SALARY"),
        ],
    ),
    (
        "Nous cherchons un Architecte Cloud (Senior) expert en Azure, Kubernetes, Terraform et Microservices. Contrat CDI, Sur site à Lyon, €68,000.",
        [
            ("Architecte Cloud", "CARGO"),
            ("Senior", "EXPERIENCE"),
            ("Azure", "CLOUD"),
            ("Kubernetes", "SKILL"),
            ("Terraform", "SKILL"),
            ("Microservices", "SKILL"),
            ("CDI", "CONTRACT"),
            ("Sur site", "WORK_MODEL"),
            ("€68,000", "SALARY"),
        ],
    ),
]


def build_records() -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    for text, pairs in HANDCRAFTED_EXAMPLES:
        entities: List[List[Any]] = []
        used_spans: List[Tuple[int, int]] = []
        for phrase, label in pairs:
            start = text.find(phrase)
            while start != -1:
                end = start + len(phrase)
                if not any(not (end <= s or start >= e) for s, e in used_spans):
                    used_spans.append((start, end))
                    entities.append([start, end, label])
                    break
                start = text.find(phrase, start + 1)
        entities.sort(key=lambda x: x[0])
        records.append({"text": text, "entities": entities})
    return records


def append_handcrafted(dataset_path: str | Path = "dataset.json") -> Dict[str, Any]:
    path = Path(dataset_path)
    with open(path, "r", encoding="utf-8") as fh:
        existing: List[Dict[str, Any]] = json.load(fh)

    seen_hashes = {
        hashlib.sha256(" ".join(item["text"].lower().split()).encode("utf-8")).hexdigest()
        for item in existing
    }

    added = 0
    for rec in build_records():
        sig = hashlib.sha256(" ".join(rec["text"].lower().split()).encode("utf-8")).hexdigest()
        if sig in seen_hashes:
            continue
        seen_hashes.add(sig)
        existing.append(rec)
        added += 1

    with open(path, "w", encoding="utf-8") as fh:
        json.dump(existing, fh, ensure_ascii=False, indent=2)

    return {"file": str(path), "total_jobs": len(existing), "added_handcrafted": added}


if __name__ == "__main__":
    print(json.dumps(append_handcrafted("dataset.json"), indent=2, ensure_ascii=False))
