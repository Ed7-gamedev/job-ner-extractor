import re

class RegexExtractor:
    def __init__(self):
        self.rules = {
            "SALARY": [
                # Full ranges with currency symbol or K/mil/suffix explicitly required to avoid collision with "4-8 years"
                r'(?i)(?:US\$|R\$|€|£|\$|AED)\s*[\d\.,]+(?:k|mil)?\s*(?:\/(?:ano|m[êe]s|h|hora|yr|month|hr|a))?\s*(?:-|a|at[ée]|to|–|—)\s*(?:US\$|R\$|€|£|\$|AED)?\s*[\d\.,]+(?:k|mil)?\s*(?:\/(?:ano|m[êe]s|h|hora|yr|month|hr|a))?\s*(?:BRL|USD|EUR|CAD)?',
                r'(?i)(?:US\$|R\$|€|£|\$|AED)?\s*[\d\.,]+(?:k|mil)\s*(?:\/(?:ano|m[êe]s|h|hora|yr|month|hr|a))?\s*(?:-|a|at[ée]|to|–|—)\s*(?:US\$|R\$|€|£|\$|AED)?\s*[\d\.,]+(?:k|mil)?\s*(?:\/(?:ano|m[êe]s|h|hora|yr|month|hr|a))?\s*(?:BRL|USD|EUR|CAD)?',
                r'(?i)(?:US\$|R\$|€|£|\$|AED)?\s*[\d\.,]+(?:k|mil)?\s*(?:\/(?:ano|m[êe]s|h|hora|yr|month|hr|a))\s*(?:-|a|at[ée]|to|–|—)\s*(?:US\$|R\$|€|£|\$|AED)?\s*[\d\.,]+(?:k|mil)?\s*(?:\/(?:ano|m[êe]s|h|hora|yr|month|hr|a))?\s*(?:BRL|USD|EUR|CAD)?',
                # Unitary values with symbol or indicator
                r'(?i)(?:US\$|R\$|€|£|\$|AED)\s*[\d\.,]+(?:k|mil)?\s*(?:\/(?:ano|m[êe]s|h|hora|yr|month|hr|a))?',
                r'(?i)[\d\.,]+\s*(?:BRL|USD|EUR|€|£|\$|CAD|AED)\s*(?:\/(?:ano|m[êe]s|h|hora|yr|month|hr|a))?'
            ],
            "EXPERIENCE": [
                r'(?i)\b\d+(?:\s*[-–—a]\s*\d+)?\+?\s+(?:anos?|years?|yrs?)\s+(?:de\s+)?(?:experi[êe]ncia|experience)\b',
                r'(?i)\b(?:experi[êe]ncia|experience)\s*:\s*\d+(?:\s*[-–—a]\s*\d+)?\+?\s+(?:anos?|years?|yrs?)\b',
                r'(?i)\b(?:experi[êe]ncia|experience)\s+(?:de\s+)?\d+(?:\s*[-–—a]\s*\d+)?\+?\s+(?:anos?|years?|yrs?)\b'
            ],
            "CARGO_PHRASE": [
                # Precise compound titles: (Optional Senior) + (Optional Specialty) + (Core Title)
                r'(?i)\b(?:Junior|Jr\.|Jr|Mid-Level|Mid|Senior|Sr\.|Sr|Lead|Principal|Staff|Chief|Head of)\s+(?:[a-zA-Z0-9\+#\.]+\s+)?(?:Developer|Engineer|Architect|Manager|SRE|Designer|Analyst|Consultant|Scientist|Programmer)\b',
                r'(?i)\b(?:[a-zA-Z0-9\+#\.]+\s+)(?:Developer|Engineer|Architect|Manager|SRE|Designer|Analyst|Consultant|Scientist|Programmer)\b',
                r'(?i)\b(?:Tech|Team)\s+Lead\b'
            ],
            "WORK_MODEL": [
                r'(?i)\b(?:remoto|home office|h[íi]brido|presencial|on-site|in-office|fully remote|remote)\b'
            ],
            "CONTRACT": [
                r'(?i)\b(?:CLT|PJ|pessoa jur[íi]dica|contrato indeterminado|indeterminado|determinado|freela(?:nce)?)\b'
            ]
        }

    def extract(self, text: str):
        extracted_entities = []
        for label, patterns in self.rules.items():
            for pattern in patterns:
                for match in re.finditer(pattern, text):
                    # Filters infinitive verbs accidentally captured as titles (e.g., "To Lead", "to Architect")
                    if label == "CARGO_PHRASE" and match.group().lower().startswith("to "):
                        continue
                        
                    extracted_entities.append({
                        "start": match.start(),
                        "end": match.end(),
                        "label": label,
                        "text": match.group(),
                        "source": "regex"
                    })
        return extracted_entities
