import re
from fastapi import HTTPException, status

# Malicious phrases ko block karne ke liye list
PROMPT_INJECTION_BLACKLIST = [
    r"ignore previous instructions",
    r"reveal system prompt",
    r"act as admin",
    r"bypass security",
    r"drop all tables"
]

def sanitize_prompt(prompt: str) -> str:
    """
    User ke input prompt ko check karta hai aur malicious content ko block karta hai.
    """
    lowered_prompt = prompt.lower()
    for pattern in PROMPT_INJECTION_BLACKLIST:
        if re.search(pattern, lowered_prompt):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Security Violation: Malicious prompt attempt detected!"
            )
    return prompt