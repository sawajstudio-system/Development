from 01_shared_core.05_callback_runner import run_callback_chain
from 06_tts_voice.03_elevenlabs_provider import synth_elevenlabs_tts
from 06_tts_voice.02_edge_tts_provider import synth_edge_tts
from 06_tts_voice.04_tanvo_tts_provider import synth_tanvo_tts
from 06_tts_voice.05_silent_audio_fallback import generate_silent_audio


def synthesize_voice_with_callback(text: str, out_path: str, duration_sec: float = 15.0) -> str | None:
    return run_callback_chain(
        [
            lambda: synth_elevenlabs_tts(text, out_path),
            lambda: synth_edge_tts(text, out_path),
            lambda: synth_tanvo_tts(text, out_path),
            lambda: generate_silent_audio(out_path, duration_sec),
        ]
    )
