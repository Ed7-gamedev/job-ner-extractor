from src.preprocessing.language_detector import LanguageDetector
from src.preprocessing.normalizer import TextNormalizer
from src.preprocessing.section_splitter import SectionSplitter


def test_offset_mapper_preserves_original_indices():
    raw = "  We   need  a   Senior Python   Developer with 5+ years.\n\nRequirements:\nPython  "
    normalizer = TextNormalizer()
    norm, mapper = normalizer.normalize(raw)

    assert "Senior Python Developer" in norm
    idx = norm.index("Python")
    orig_start, orig_end = mapper.map_span(idx, idx + len("Python"))
    assert raw[orig_start:orig_end] == "Python"
    assert raw[orig_start:orig_end] == mapper.original_slice(idx, idx + len("Python"))


def test_language_detector_multilingual():
    detector = LanguageDetector()
    assert detector.detect("We are looking for a Senior Python Developer with experience.") == "en"
    assert detector.detect("Buscamos desenvolvedor Python sênior com experiência e requisitos.") == "pt"
    assert detector.detect("Buscamos desarrollador con experiencia en requisitos del puesto.") == "es"
    assert detector.detect("Nous recherchons un développeur avec expérience et compétences.") == "fr"


def test_section_splitter():
    text = (
        "Senior Python Engineer\n"
        "Requirements:\n"
        "Python, Django\n"
        "Benefits:\n"
        "Health insurance\n"
    )
    sections = SectionSplitter().split(text)
    assert "Senior Python Engineer" in sections["header"]
    assert "Python, Django" in sections["requirements"]
    assert "Health insurance" in sections["benefits"]
