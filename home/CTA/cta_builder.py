def build_cta(message="Subscribe for daily trilingual Hadis"):
    return {"scene": "cta", "message": message.strip()}

def run(*args, **kwargs):
    return build_cta(message=kwargs.get("message", "Subscribe for daily trilingual Hadis"))
