from 04_ai_script.10_script_callback import generate_script_with_callback


def build_intro_title() -> str:
    return generate_script_with_callback(
        "Write a 3-word Islamic video intro title. Only output text.",
        fallback_text="SAWAJ STUDIO Presents",
    )
