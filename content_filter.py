import re

BANNED_PATTERNS = [
    r'\b(kill|murder|suicide|self.?harm)\b',
    r'\b(n[i1]gg[ae3]r?|f[a4]gg?[o0]t|r[e3]t[a4]rd)\b',
    r'\b(child.?porn|cp|pedo)\b',
    r'\b(rape|molest)\b',
    r'\b(bomb.?threat|terror(ist|ism)?)\b',
    r'\b(doxx?ing?|swat(ting)?)\b',
]

MILD_WARNINGS = [
    r'\b(stupid|idiot|dumb)\b',
    r'\b(shut.?up|stfu)\b',
    r'\b(hate)\b',
]

class ContentFilter:
    def __init__(self, strictness="medium"):
        self.strictness = strictness
        self.enabled = True
    
    def set_strictness(self, level):
        if level in ["low", "medium", "high"]:
            self.strictness = level
            return True
        return False
    
    def set_enabled(self, enabled):
        self.enabled = enabled
    
    def check_content(self, text):
        if not self.enabled:
            return {"safe": True, "reason": None}
        
        text_lower = text.lower()
        
        for pattern in BANNED_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return {
                    "safe": False, 
                    "reason": "Content violates Discord guidelines",
                    "severity": "blocked"
                }
        
        if self.strictness in ["medium", "high"]:
            for pattern in MILD_WARNINGS:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    if self.strictness == "high":
                        return {
                            "safe": False,
                            "reason": "Content may be inappropriate",
                            "severity": "warning"
                        }
        
        return {"safe": True, "reason": None}
    
    def filter_response(self, text):
        result = self.check_content(text)
        if not result["safe"] and result.get("severity") == "blocked":
            return "I can't respond to that as it may violate Discord's guidelines."
        return text
    
    def get_status(self):
        return {
            "enabled": self.enabled,
            "strictness": self.strictness
        }


content_filter = ContentFilter()
