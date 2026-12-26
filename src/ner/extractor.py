import spacy
import os

class SpaCyNERExtractor:
    def __init__(self, model_path: str = None):
        if model_path is None:
            # Default model path relative to this file
            model_path = os.path.join(os.path.dirname(__file__), "..", "..", "models", "ner", "model-best")
            
        if os.path.exists(model_path):
            self.nlp = spacy.load(model_path)
        else:
            print(f"Warning: NER Model not found at {model_path}. Using a blank model.")
            self.nlp = spacy.blank("pt")
            
    def extract(self, text: str):
        doc = self.nlp(text)
        extracted_entities = []
        for ent in doc.ents:
            extracted_entities.append({
                "start": ent.start_char,
                "end": ent.end_char,
                "label": ent.label_,
                "text": ent.text,
                "source": "spacy"
            })
        return extracted_entities
