from config.paths import track_used

def format_prompt(prompt: str, tone: str = "calm") -> str:
    track_used("ai_text/base.py")
    return f"Write in a {tone} tone.\n\n{prompt}"

def clean_ai_response(text: str | None) -> str:
    track_used("ai_text/base.py")
    return " ".join((text or "").strip().split())
