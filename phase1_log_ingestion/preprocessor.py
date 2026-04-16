import re
import string

class Preprocessor:
    def __init__(self, config):
        self.config = config.get("preprocessing", {})
        self.lowercase = self.config.get("lowercase", True)
        self.mask_ips = self.config.get("mask_ips", True)
        self.mask_emails = self.config.get("mask_emails", True)
        
        # Pre-compile regexes for performance
        self.ip_regex = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
        self.email_regex = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        # Masking credit cards and other potential variables
        self.cc_regex = re.compile(r'\b(?:\d[ -]*?){13,16}\b')
        
    def process(self, text):
        if not isinstance(text, str):
            return ""
        
        if self.lowercase:
            text = text.lower()
            
        if self.mask_ips:
            text = self.ip_regex.sub('<IP>', text)
            
        if self.mask_emails:
            text = self.email_regex.sub('<EMAIL>', text)
            
        # Mask credit cards regardless (usually a good idea in prod)
        text = self.cc_regex.sub('<CC>', text)
        
        return text

    def tokenize(self, text):
        # simple whitespace/punctuation tokenization
        # Replace punctuation with space, then split
        translator = str.maketrans(string.punctuation, ' ' * len(string.punctuation))
        cleaned = text.translate(translator)
        return cleaned.split()
