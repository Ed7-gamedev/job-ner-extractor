import re
from src.ontology.knowledge_base import ONTOLOGY


class SkillMatcher:
    def __init__(self):
        # Builds an ordered list from longest to shortest (greedy matching)
        # Ensures that "AWS S3" is captured before "AWS" and "API REST" before "API"
        all_terms = []
        for label, terms in ONTOLOGY.items():
            for term in terms:
                all_terms.append((label, term))
        self._sorted_terms = sorted(all_terms, key=lambda x: -len(x[1]))

    def extract(self, text: str):
        extracted_entities = []
        matched_spans = []

        STRICT_CASE_TERMS = {"R", "C", "Go"}

        for label, term in self._sorted_terms:
            if term in STRICT_CASE_TERMS:
                pattern = re.compile(r'(?<![\w])' + re.escape(term) + r'(?![\w])')
            else:
                pattern = re.compile(r'(?<![\w])' + re.escape(term) + r'(?![\w])', re.IGNORECASE)
                
            for match in pattern.finditer(text):
                start, end = match.start(), match.end()
                # Ignore if already covered by a larger span (greedy)
                overlap = any(s <= start < e or s < end <= e for s, e in matched_spans)
                if not overlap:
                    matched_spans.append((start, end))
                    extracted_entities.append({
                        "start": start,
                        "end": end,
                        "label": label,
                        "text": match.group(),
                        "source": "skill_matcher"
                    })
        return extracted_entities
