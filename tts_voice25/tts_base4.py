import subprocess
from config9.paths3 import track_used
from hindi16.hindi_tts_config5 import get_hindi_voice_settings
from tts_voice25.edge_tts_fetching2 import generate_edge_tts
from tts_voice25.elevenlabs_fetching3 import generate_elevenlabs_tts

def synthesize_hindi_voice(hindi_text: str, output_mp3: str) -> str:
    track_used("tts_voice25/tts_base4.py")
    cfg = get_hindi_voice_settings()
    if generate_edge_tts(hindi_text, output_mp3, cfg["voice"]):
        return output_mp3
    if generate_elevenlabs_tts(hindi_text, output_mp3):
        return output_mp3
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "10", output_mp3],
        check=False,
    )
    return output_mp3
