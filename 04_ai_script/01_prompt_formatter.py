def build_script_prompt(source_text: str, segments: int = 3) -> str:
    return (
        f"Create a concise Islamic video script with {segments} short segments in Hindi and English "
        f"based on: {source_text}"
    )
