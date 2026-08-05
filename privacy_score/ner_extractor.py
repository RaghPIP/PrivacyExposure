import re 
from typing import List, Dict, Any

# Simple NER extractor without spaCy (to avoid compatibility issues)
class NERExtractor:
    """Simple NER extractor for personal information combining spaCy and Regex"""
    
    def __init__(self):
        self.nlp = None
        try:
            import spacy
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                # Try to download the model dynamically
                try:
                    import subprocess
                    import sys
                    subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
                    self.nlp = spacy.load("en_core_web_sm")
                except Exception as e:
                    print(f"[NER] Failed to download/load 'en_core_web_sm' model: {e}")
        except ImportError:
            print("[NER] spaCy package not installed, using regex-only mode.")

    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract entities from text using spaCy (if available) and regex fallback/combination"""
        entities = []
        captured_spans = []  # List of tuples (start, end) to prevent duplicates/overlaps

        def add_entity(entity_text: str, label: str, start: int, end: int):
            # Check overlap with already captured spans
            for s, e in captured_spans:
                if max(s, start) < min(e, end):
                    return  # Overlaps with an existing span
            entities.append({'text': entity_text, 'label': label})
            captured_spans.append((start, end))

        # 1. Regex checks for high-precision structured data
        # Email pattern
        for match in re.finditer(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text):
            add_entity(match.group(), 'EMAIL', match.start(), match.end())
        
        # Phone pattern (US format)
        for match in re.finditer(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text):
            add_entity(match.group(), 'PHONE', match.start(), match.end())
        
        # SSN pattern
        for match in re.finditer(r'\b\d{3}-\d{2}-\d{4}\b', text):
            add_entity(match.group(), 'SSN', match.start(), match.end())
        
        # Credit card pattern (basic)
        for match in re.finditer(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', text):
            add_entity(match.group(), 'CREDIT_CARD', match.start(), match.end())

        # 2. Extract using spaCy if available
        if self.nlp:
            try:
                doc = self.nlp(text)
                for ent in doc.ents:
                    label = ent.label_
                    # Map spaCy entity labels to the data weights categories
                    if label == "PERSON":
                        add_entity(ent.text, "PERSON", ent.start_char, ent.end_char)
                    elif label == "ORG":
                        add_entity(ent.text, "ORG", ent.start_char, ent.end_char)
                    elif label in ("GPE", "LOC"):
                        add_entity(ent.text, "ADDRESS", ent.start_char, ent.end_char)
                    elif label == "DATE":
                        add_entity(ent.text, "DATE", ent.start_char, ent.end_char)
            except Exception as e:
                print(f"[NER] Error during spaCy extraction: {e}")

        # 3. Fallback regex for PERSON names if spaCy is not loaded
        if not self.nlp:
            for match in re.finditer(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', text):
                add_entity(match.group(), 'PERSON', match.start(), match.end())

        return entities

# Legacy function for backward compatibility
def extract(text: str) -> List[Dict[str, str]]:
    """Legacy function for backward compatibility"""
    extractor = NERExtractor()
    entities = extractor.extract_entities(text)
    return [{'entity': ent['text'], 'type': ent['label']} for ent in entities]

if __name__ == "__main__":
    sample_text = """
    Alice Johnson's email is alice.johnson@example.com and her phone number is 987-654-3210.
    She lives in San Francisco and works at OpenAI. Her SSN is 123-45-6789.
    """

    extractor = NERExtractor()
    ents = extractor.extract_entities(sample_text)
    print("Extracted Entities:", ents)