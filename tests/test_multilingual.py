from src.pipeline.orchestrator import HybridExtractionPipeline


def test_multilingual_job_descriptions():
    pipeline = HybridExtractionPipeline(use_semantic=False)

    pt_text = "Vaga: Desenvolvedor Python Sênior em São Paulo (Híbrido). 5+ anos de experiência com Django e Postgres."
    es_text = "Buscamos Desarrollador con 3 años de experiencia en React.js, Docker y AWS. Salario: €3.500."
    fr_text = "Nous recherchons un Développeur avec 4 ans d'expérience en TypeScript, Kubernetes et GitLab."

    res_pt = pipeline.process(pt_text)
    res_es = pipeline.process(es_text)
    res_fr = pipeline.process(fr_text)

    assert res_pt.language == "pt"
    assert "Python" in res_pt.structured.get("programming_languages", [])
    assert "PostgreSQL" in res_pt.structured.get("databases", [])

    assert res_es.language == "es"
    assert "React" in res_es.structured.get("frameworks", [])
    assert "AWS" in res_es.structured.get("cloud_platforms", [])

    assert res_fr.language == "fr"
    assert "TypeScript" in res_fr.structured.get("programming_languages", [])
    assert "Kubernetes" in res_fr.structured.get("tools", [])
