"""Password strength rules. Pure functions: no I/O, no logging."""
import string

COMMON_PASSWORDS = {
    "123456", "12345678", "123456789", "password", "qwerty",
    "111111", "abc123", "letmein", "admin", "welcome", "iloveyou",
}


def check_password(password: str) -> dict:
    if password.lower() in COMMON_PASSWORDS:
        return {"score": 0, "label": "weak", "reasons": ["is a commonly used password"]}

    # One point per rule that passes; missing rules become reasons.
    rules = [
        (len(password) >= 8, "shorter than 8 characters"),
        (len(password) >= 12, "shorter than 12 characters"),
        (any(c.islower() for c in password) and any(c.isupper() for c in password),
         "does not mix upper and lower case"),
        (any(c.isdigit() for c in password), "has no digits"),
        (any(c in string.punctuation for c in password), "has no symbols"),
    ]
    points = sum(1 for passed, _ in rules if passed)
    reasons = [reason for passed, reason in rules if not passed]

    score = min(points, 4)  # 5 rules, but the score scale is 0-4
    if score <= 1:
        label = "weak"
    elif score <= 3:
        label = "medium"
    else:
        label = "strong"
    return {"score": score, "label": label, "reasons": reasons}
