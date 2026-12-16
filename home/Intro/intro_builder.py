def build_intro(title="Sawajstudio Hadis", subtitle="Arabic • Hindi • English"):
    return {"scene": "intro", "title": title.strip(), "subtitle": subtitle.strip()}

def run(*args, **kwargs):
    return build_intro(title=kwargs.get("title", "Sawajstudio Hadis"), subtitle=kwargs.get("subtitle", "Arabic • Hindi • English"))
