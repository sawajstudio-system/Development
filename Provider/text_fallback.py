from Provider import gemini, groq, openrouter

def generate_with_fallback(prompt: str, model: str | None = None) -> dict:
    providers = [("gemini", lambda p: gemini.generate_text(p, model=model or "gemini-2.5-flash")), ("groq", lambda p: groq.generate_text(p, model=model or "llama-3.3-70b-versatile")), ("openrouter", lambda p: openrouter.generate_text(p, model=model or "openrouter/free"))]
    errors = []
    for name, fn in providers:
        try:
            text = (fn(prompt) or "").strip()
            if text:
                return {"provider": name, "text": text}
        except Exception as exc:
            errors.append(f"{name}: {exc}")
    raise RuntimeError("All text providers failed: " + " | ".join(errors))

def run(*args, **kwargs):
    prompt = kwargs.get("prompt") or (args[0] if args else "")
    return generate_with_fallback(prompt=prompt, model=kwargs.get("model"))
