from 01_shared_core.05_callback_runner import run_callback_chain
from 04_ai_script.03_gemini_provider import generate_with_gemini
from 04_ai_script.04_groq_provider import generate_with_groq
from 04_ai_script.05_openrouter_provider import generate_with_openrouter
from 04_ai_script.06_nvidia_provider import generate_with_nvidia
from 04_ai_script.07_cohere_provider import generate_with_cohere


def generate_script_with_callback(prompt: str, fallback_text: str) -> str:
    return run_callback_chain(
        [
            lambda: generate_with_gemini(prompt),
            lambda: generate_with_groq(prompt),
            lambda: generate_with_openrouter(prompt),
            lambda: generate_with_nvidia(prompt),
            lambda: generate_with_cohere(prompt),
        ],
        default=fallback_text,
    )
