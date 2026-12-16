def build_outro(closing_text="JazakAllah Khair for watching"):
    return {"scene": "outro", "closing_text": closing_text.strip()}

def run(*args, **kwargs):
    return build_outro(closing_text=kwargs.get("closing_text", "JazakAllah Khair for watching"))
