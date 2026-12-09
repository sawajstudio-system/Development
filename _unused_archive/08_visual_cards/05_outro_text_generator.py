from 04_ai_script.10_script_callback import generate_script_with_callback


def build_outro_phrase() -> str:
    return generate_script_with_callback(
        "Write a 3-word Islamic video outro phrase. Only output text.",
        fallback_text="JazakAllah Khair",
    )
