import os
from pipelines._runner import render_hadees_pipeline
def run():
    return render_hadees_pipeline(
        "long", 1920, 1080,
        int(os.getenv("HADEES_COUNT", "5") or "5"), True,
    )
