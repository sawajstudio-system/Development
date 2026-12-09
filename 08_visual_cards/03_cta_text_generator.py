from 04_ai_script.10_script_callback import generate_script_with_callback


def build_cta_text() -> str:
    return generate_script_with_callback(
        "Write a 4-word Call To Action for an Islamic video. Only output text.",
        fallback_text="Like • Subscribe • Comment • Follow",
    )
