from src.ontology.resolver import OntologyResolver


def test_ontology_alias_and_hierarchy_resolution():
    resolver = OntologyResolver()

    js = resolver.resolve("JS")
    assert js is not None
    assert js.canonical_name == "JavaScript"
    assert js.category == "PROGRAMMING_LANGUAGE"
    assert js.parent_category == "SKILL"

    pg = resolver.resolve("Postgres")
    assert pg is not None
    assert pg.canonical_name == "PostgreSQL"
    assert pg.category == "DATABASE"

    aws = resolver.resolve("Amazon Web Services")
    assert aws is not None
    assert aws.canonical_name == "AWS"
    assert aws.category == "CLOUD_PLATFORM"


def test_ontology_exact_extraction():
    resolver = OntologyResolver()
    ents = resolver.extract("Experience with React.js, Postgres, and Amazon Web Services.")
    canon = {(e.normalized, e.label) for e in ents}
    assert ("React", "FRAMEWORK") in canon
    assert ("PostgreSQL", "DATABASE") in canon
    assert ("AWS", "CLOUD_PLATFORM") in canon
