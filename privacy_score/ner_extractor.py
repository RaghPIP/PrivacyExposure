import re 
from typing import List, Dict, Any

# Simple NER extractor without spaCy (to avoid compatibility issues)
class NERExtractor:
    """Simple NER extractor for personal information"""
    
    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract entities from text using regex patterns"""
        entities = []
        
        # Email pattern
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        for email in emails:
            entities.append({'text': email, 'label': 'EMAIL'})
        
        # Phone pattern (US format)
        phones = re.findall(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text)
        for phone in phones:
            entities.append({'text': phone, 'label': 'PHONE'})
        
        # SSN pattern
        ssns = re.findall(r'\b\d{3}-\d{2}-\d{4}\b', text)
        for ssn in ssns:
            entities.append({'text': ssn, 'label': 'SSN'})
        
        # Credit card pattern (basic)
        credit_cards = re.findall(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', text)
        for cc in credit_cards:
            entities.append({'text': cc, 'label': 'CREDIT_CARD'})
        
        # Names (simple pattern - capitalized words)
        names = re.findall(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', text)
        for name in names:
            entities.append({'text': name, 'label': 'PERSON'})
        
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