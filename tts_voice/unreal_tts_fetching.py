from config.paths import track_used
from tts_voice.edge_tts_fetching import synth_edge_tts

def synth_unreal_tts(text: str, output_path: str, voice: str = "hi-IN-SwaraNeural"):
    track_used("tts_voice/unreal_tts_fetching.py")
    return synth_edge_tts(text, output_path, voice=voice)
