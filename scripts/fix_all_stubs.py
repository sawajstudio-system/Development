import base64
import pathlib

FFMPEG_SRC = '''"""Common FFmpeg renderer with Asset font selection and concat helper."""
import os
import shutil
import subprocess
import tempfile
import urllib.request


def ensure_ffmpeg():
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg binary is not installed in PATH.")


def download_media(url, dest_path):
    os.makedirs(os.path.dirname(os.path.abspath(dest_path)), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "SawajstudioBot/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest_path, "wb") as out:
        out.write(resp.read())
    return dest_path


def pick_font(font_path=None, lang="hindi"):
    if font_path and os.path.isfile(font_path):
        return font_path
    candidates = {
        "hindi": [
            "Asset/Font_download/Hindi/NotoSansDevanagari-Variable.ttf",
            "Asset/Font_download/Hindi/Mukta-Bold.ttf",
        ],
        "arabic": [
            "Asset/Font_download/Arabic/NotoNaskhArabic-Variable.ttf",
            "Asset/Font_download/Arabic/Amiri-Regular.ttf",
        ],
        "english": [
            "Asset/Font_download/English/Inter-Variable.ttf",
            "Asset/Font_download/English/Montserrat-Variable.ttf",
        ],
    }
    for path in candidates.get((lang or "hindi").lower(), []):
        if os.path.isfile(path):
            return path
    return None


def _escape_drawtext(text):
    cleaned = (text or "").replace("\\", "/").replace(":", "\\:").replace("'", "").replace('"', "")
    return " ".join(cleaned.splitlines()).strip()


def render_mp4(
    bg_video_path,
    output_mp4,
    title_text="",
    body_text="",
    duration=15,
    width=1080,
    height=1920,
    audio_path=None,
    font_path=None,
    lang="hindi",
):
    ensure_ffmpeg()
    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)
    safe_title = _escape_drawtext(title_text)[:120]
    safe_body = _escape_drawtext(body_text)[:300]
    chosen_font = pick_font(font_path=font_path, lang=lang)
    fp = chosen_font.replace("\\", "/") if chosen_font else ""
    font_opt = f":fontfile={fp}" if fp else ""
    vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps=30"
    if safe_title:
        vf += f",drawtext=text={safe_title}{font_opt}:x=(w-text_w)/2:y=h*0.18:fontsize=48:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=12"
    if safe_body:
        vf += f",drawtext=text={safe_body}{font_opt}:x=(w-text_w)/2:y=h*0.55:fontsize=36:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=12"
    cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-i", bg_video_path]
    if audio_path and os.path.isfile(audio_path):
        cmd += ["-i", audio_path, "-map", "0:v:0", "-map", "1:a:0", "-shortest"]
    else:
        cmd += ["-t", str(max(1, int(duration)))]
    cmd += ["-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "23", output_mp4]
    subprocess.run(cmd, check=True)
    return output_mp4


def concat_videos(video_paths, output_mp4):
    ensure_ffmpeg()
    valid_paths = [p for p in (video_paths or []) if p and os.path.isfile(p)]
    if not valid_paths:
        raise ValueError("No valid video files provided to concat_videos().")
    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)
    if len(valid_paths) == 1:
        shutil.copyfile(valid_paths[0], output_mp4)
        return output_mp4
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        for vp in valid_paths:
            abs_vp = os.path.abspath(vp).replace("\\", "/").replace("'", "")
            tf.write(f"file {abs_vp}\\n")
        list_file = tf.name
    try:
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", output_mp4]
        subprocess.run(cmd, check=True)
    finally:
        if os.path.exists(list_file):
            os.remove(list_file)
    return output_mp4


def run(*args, **kwargs):
    if kwargs.get("video_paths") is not None or kwargs.get("mode") == "concat":
        return concat_videos(
            video_paths=kwargs.get("video_paths") or (args[0] if args else []),
            output_mp4=kwargs["output_mp4"],
        )
    return render_mp4(
        bg_video_path=kwargs["bg_video_path"],
        output_mp4=kwargs["output_mp4"],
        title_text=kwargs.get("title_text", ""),
        body_text=kwargs.get("body_text", ""),
        duration=kwargs.get("duration", 15),
        width=kwargs.get("width", 1080),
        height=kwargs.get("height", 1920),
        audio_path=kwargs.get("audio_path"),
        font_path=kwargs.get("font_path"),
        lang=kwargs.get("lang", "hindi"),
    )
'''

STUB_FILES = {
    "Provider/cloudflare_auth.py": '''"""Provider: Cloudflare Workers AI / R2 auth helper."""
import os


def get_cloudflare_config() -> dict:
    account_id = (os.getenv("CF_ACCOUNT_ID") or os.getenv("CLOUDFLARE_ACCOUNT_ID") or "").strip()
    token = (os.getenv("CF_API_TOKEN") or os.getenv("CLOUDFLARE_API_TOKEN") or "").strip()
    return {"account_id": account_id, "configured": bool(account_id and token), "token": token}


def run(*args, **kwargs):
    return get_cloudflare_config()
''',
    "Provider/cohere.py": '''"""Provider: Cohere chat text generator."""
import json
import os
import urllib.request


def generate_text(prompt: str, model: str = "command-r-plus") -> str:
    key = (os.getenv("COHERE_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("COHERE_API_KEY not set")
    url = "https://api.cohere.com/v2/chat"
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = ((data.get("message") or {}).get("content") or [])
    return "".join(item.get("text", "") for item in content if isinstance(item, dict)).strip()


def run(*args, **kwargs):
    prompt = kwargs.get("prompt") or (args[0] if args else "")
    return generate_text(prompt, model=kwargs.get("model", "command-r-plus"))
''',
    "Provider/coverr.py": '''"""Provider: Coverr stock video search fallback to Pexels/Pixabay."""
from Provider import pexels, pixabay


def search_videos(query: str = "calm mosque night sky", per_page: int = 5) -> list[dict]:
    for fn in (pexels.search_videos, pixabay.search_videos):
        try:
            items = fn(query=query, per_page=per_page)
            if items:
                return items
        except Exception:
            continue
    return []


def run(*args, **kwargs):
    query = kwargs.get("query") or (args[0] if args else "calm mosque night sky")
    return search_videos(query=query, per_page=kwargs.get("per_page", 5))
''',
    "Provider/freesound.py": '''"""Provider: Freesound audio search helper."""
import json
import os
import urllib.parse
import urllib.request


def search_sounds(query: str = "soft ambient wind", per_page: int = 5) -> list[dict]:
    key = (os.getenv("FREESOUND_API_KEY") or "").strip()
    if not key:
        return []
    q = urllib.parse.quote((query or "soft ambient wind").strip())
    url = f"https://freesound.org/apiv2/search/text/?query={q}&page_size={max(1, int(per_page))}&token={key}"
    req = urllib.request.Request(url, headers={"User-Agent": "SawajstudioBot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return [
        {"provider": "freesound", "id": hit.get("id"), "name": hit.get("name")}
        for hit in (data.get("results") or [])
    ]


def run(*args, **kwargs):
    query = kwargs.get("query") or (args[0] if args else "soft ambient wind")
    return search_sounds(query=query, per_page=kwargs.get("per_page", 5))
''',
    "Provider/magichour.py": '''"""Provider: MagicHour visual fallback helper."""
from Provider import pexels, pixabay


def search_videos(query: str = "golden hour sky clouds", per_page: int = 5) -> list[dict]:
    for fn in (pexels.search_videos, pixabay.search_videos):
        try:
            items = fn(query=query, per_page=per_page)
            if items:
                return items
        except Exception:
            continue
    return []


def run(*args, **kwargs):
    query = kwargs.get("query") or (args[0] if args else "golden hour sky clouds")
    return search_videos(query=query, per_page=kwargs.get("per_page", 5))
''',
    "Provider/nvidia.py": '''"""Provider: NVIDIA NIM chat completions helper."""
import json
import os
import urllib.request


def generate_text(prompt: str, model: str = "meta/llama-3.3-70b-instruct") -> str:
    key = (os.getenv("NVIDIA_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("NVIDIA_API_KEY not set")
    url = "https://integrate.api.nvidia.com/v1/chat/completions"
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return (data.get("choices") or [{}])[0].get("message", {}).get("content", "").strip()


def run(*args, **kwargs):
    prompt = kwargs.get("prompt") or (args[0] if args else "")
    return generate_text(prompt, model=kwargs.get("model", "meta/llama-3.3-70b-instruct"))
''',
    "Provider/pollinations.py": '''"""Provider: Pollinations image URL builder."""
import urllib.parse


def build_image_url(prompt: str, width: int = 1080, height: int = 1920) -> str:
    q = urllib.parse.quote((prompt or "peaceful islamic sky").strip())
    return f"https://image.pollinations.ai/prompt/{q}?width={int(width)}&height={int(height)}&nologo=true"


def run(*args, **kwargs):
    prompt = kwargs.get("prompt") or (args[0] if args else "peaceful islamic sky")
    return build_image_url(prompt=prompt, width=kwargs.get("width", 1080), height=kwargs.get("height", 1920))
''',
    "Provider/qf_auth.py": '''"""Provider: Qianfan / QF auth helper."""
import os


def get_qf_token() -> str:
    return (os.getenv("QF_API_KEY") or os.getenv("QIANFAN_API_KEY") or "").strip()


def run(*args, **kwargs):
    return {"configured": bool(get_qf_token())}
''',
    "Provider/sticker.py": '''"""Provider: Local sticker asset lookup."""
from pathlib import Path


def resolve_sticker(name: str = "star", pack: str = "lucide_icons") -> str | None:
    clean = (name or "star").strip()
    base = Path("Asset/Sticker_download") / pack
    for ext in (".svg", ".png"):
        p = base / f"{clean}{ext}"
        if p.is_file():
            return str(p)
        p_sticker = base / f"sticker_{clean}{ext}"
        if p_sticker.is_file():
            return str(p_sticker)
    return None


def run(*args, **kwargs):
    return resolve_sticker(name=kwargs.get("name") or (args[0] if args else "star"), pack=kwargs.get("pack", "lucide_icons"))
''',
    "Provider/style_festival.py": '''"""Provider: Festival and spiritual visual style preset helper."""


def get_style_preset(style_name: str = "ramadan_calm") -> dict:
    presets = {
        "ramadan_calm": {"palette": ["#0F172A", "#F59E0B", "#FEF3C7"], "font_lang": "arabic", "mood": "serene"},
        "daily_hadis": {"palette": ["#111827", "#10B981", "#ECFDF5"], "font_lang": "hindi", "mood": "reflective"},
        "golden_hour": {"palette": ["#1E293B", "#F97316", "#FFF7ED"], "font_lang": "english", "mood": "warm"},
    }
    return presets.get((style_name or "daily_hadis").lower(), presets["daily_hadis"])


def run(*args, **kwargs):
    return get_style_preset(style_name=kwargs.get("style_name") or (args[0] if args else "daily_hadis"))
''',
    "Provider/tanvo.py": '''"""Provider: Tanvo / narration text helper."""


def format_narration(text: str, max_chars: int = 400) -> str:
    cleaned = " ".join((text or "").split()).strip()
    return cleaned[: max(1, int(max_chars))].strip()


def run(*args, **kwargs):
    text = kwargs.get("text") or (args[0] if args else "")
    return format_narration(text=text, max_chars=kwargs.get("max_chars", 400))
''',
    "home/CTA_3sec8/Fetching/text.py": '''"""CTA Fetching: CTA text builder."""
from home.CTA import cta_builder


def fetch_cta_text(message: str = "Subscribe for daily trilingual Hadis") -> dict:
    return cta_builder.build_cta(message=message)


def run(*args, **kwargs):
    return fetch_cta_text(message=kwargs.get("message", "Subscribe for daily trilingual Hadis"))
''',
    "home/CTA_3sec8/Fetching/visual.py": '''"""CTA Fetching: CTA background visual selector."""
from Provider import visual_fallback


def fetch_cta_visual(query: str = "calm mosque night sky") -> dict:
    items = visual_fallback.search_videos_fallback(query=query, per_page=3)
    return items[0] if items else {}


def run(*args, **kwargs):
    return fetch_cta_visual(query=kwargs.get("query", "calm mosque night sky"))
''',
    "home/CTA_3sec8/Fetching/audio.py": '''"""CTA Fetching: CTA narration audio helper."""
from home.Common import voiceover_helper


def fetch_cta_audio(text: str = "Subscribe for daily trilingual Hadis", output_path: str = "tmp/cta_audio.mp3"):
    return voiceover_helper.synthesize_narration(text=text, output_audio_path=output_path)


def run(*args, **kwargs):
    return fetch_cta_audio(text=kwargs.get("text", "Subscribe for daily trilingual Hadis"), output_path=kwargs.get("output_path", "tmp/cta_audio.mp3"))
''',
    "home/CTA_3sec8/Fetching/run_fetch.py": '''"""CTA Fetching: Combined CTA asset fetcher."""
from home.CTA_3sec8.Fetching import audio, text, visual


def run(*args, **kwargs):
    msg = kwargs.get("message", "Subscribe for daily trilingual Hadis")
    return {
        "text": text.fetch_cta_text(msg),
        "visual": visual.fetch_cta_visual(kwargs.get("query", "calm mosque night sky")),
        "audio": audio.fetch_cta_audio(msg) if kwargs.get("with_audio") else None,
    }
''',
    "home/CTA_3sec8/Gdrive_Upload/upload_drive.py": '''"""CTA Gdrive Upload wrapper."""
from home.Hadis.Long_3m_to_10m.Gdrive_Upload import upload_drive


def run(*args, **kwargs):
    return upload_drive.run(*args, **kwargs)
''',
    "home/Intro_1sec3/Fetching/text.py": '''"""Intro Fetching: Intro title & subtitle builder."""
from home.Intro import intro_builder


def fetch_intro_text(title: str = "Sawajstudio Hadis", subtitle: str = "Arabic • Hindi • English") -> dict:
    return intro_builder.build_intro(title=title, subtitle=subtitle)


def run(*args, **kwargs):
    return fetch_intro_text(title=kwargs.get("title", "Sawajstudio Hadis"), subtitle=kwargs.get("subtitle", "Arabic • Hindi • English"))
''',
    "home/Intro_1sec3/Fetching/visual.py": '''"""Intro Fetching: Intro background visual selector."""
from Provider import visual_fallback


def fetch_intro_visual(query: str = "golden hour sky clouds") -> dict:
    items = visual_fallback.search_videos_fallback(query=query, per_page=3)
    return items[0] if items else {}


def run(*args, **kwargs):
    return fetch_intro_visual(query=kwargs.get("query", "golden hour sky clouds"))
''',
    "home/Intro_1sec3/Fetching/audio.py": '''"""Intro Fetching: Intro audio helper."""
from home.Common import voiceover_helper


def fetch_intro_audio(text: str = "", output_path: str = "tmp/intro_audio.mp3"):
    if not (text or "").strip():
        return None
    return voiceover_helper.synthesize_narration(text=text, output_audio_path=output_path)


def run(*args, **kwargs):
    return fetch_intro_audio(text=kwargs.get("text", ""), output_path=kwargs.get("output_path", "tmp/intro_audio.mp3"))
''',
    "home/Intro_1sec3/Fetching/emoji.py": '''"""Intro Fetching: Intro emoji resolver."""
from Provider import emoji


def run(*args, **kwargs):
    return emoji.run(*args, **kwargs)
''',
    "home/Intro_1sec3/Fetching/sticker.py": '''"""Intro Fetching: Intro sticker resolver."""
from Provider import sticker


def run(*args, **kwargs):
    return sticker.run(*args, **kwargs)
''',
    "home/Intro_1sec3/Fetching/style.py": '''"""Intro Fetching: Intro style preset resolver."""
from Provider import style_festival


def run(*args, **kwargs):
    return style_festival.run(*args, **kwargs)
''',
    "home/Intro_1sec3/Fetching/asset_download.py": '''"""Intro Fetching: Media downloader wrapper."""
from home.Common import ffmpeg_renderer


def download_intro_asset(url: str, dest_path: str = "tmp/intro_bg.mp4") -> str:
    return ffmpeg_renderer.download_media(url, dest_path)


def run(*args, **kwargs):
    return download_intro_asset(url=kwargs["url"], dest_path=kwargs.get("dest_path", "tmp/intro_bg.mp4"))
''',
    "home/Intro_1sec3/Fetching/run_fetch.py": '''"""Intro Fetching: Combined Intro asset fetcher."""
from home.Intro_1sec3.Fetching import emoji, sticker, style, text, visual


def run(*args, **kwargs):
    return {
        "text": text.fetch_intro_text(kwargs.get("title", "Sawajstudio Hadis"), kwargs.get("subtitle", "Arabic • Hindi • English")),
        "visual": visual.fetch_intro_visual(kwargs.get("query", "golden hour sky clouds")),
        "style": style.get_style_preset(kwargs.get("style_name", "daily_hadis")),
        "emoji": emoji.resolve_emoji(kwargs.get("emoji_hex", "2728")),
        "sticker": sticker.resolve_sticker(kwargs.get("sticker_name", "sparkles")),
    }
''',
    "home/Intro_1sec3/Gdrive_Upload/upload_drive.py": '''"""Intro Gdrive Upload wrapper."""
from home.Hadis.Long_3m_to_10m.Gdrive_Upload import upload_drive


def run(*args, **kwargs):
    return upload_drive.run(*args, **kwargs)
''',
    "home/Outro_1sec2/Fetching/text.py": '''"""Outro Fetching: Outro closing text builder."""
from home.Outro import outro_builder


def fetch_outro_text(closing_text: str = "JazakAllah Khair for watching") -> dict:
    return outro_builder.build_outro(closing_text=closing_text)


def run(*args, **kwargs):
    return fetch_outro_text(closing_text=kwargs.get("closing_text", "JazakAllah Khair for watching"))
''',
    "home/Outro_1sec2/Fetching/visual.py": '''"""Outro Fetching: Outro visual selector."""
from Provider import visual_fallback


def fetch_outro_visual(query: str = "calm mosque night sky") -> dict:
    items = visual_fallback.search_videos_fallback(query=query, per_page=3)
    return items[0] if items else {}


def run(*args, **kwargs):
    return fetch_outro_visual(query=kwargs.get("query", "calm mosque night sky"))
''',
    "home/Outro_1sec2/Fetching/audio.py": '''"""Outro Fetching: Outro audio helper."""
from home.Common import voiceover_helper


def fetch_outro_audio(text: str = "", output_path: str = "tmp/outro_audio.mp3"):
    if not (text or "").strip():
        return None
    return voiceover_helper.synthesize_narration(text=text, output_audio_path=output_path)


def run(*args, **kwargs):
    return fetch_outro_audio(text=kwargs.get("text", ""), output_path=kwargs.get("output_path", "tmp/outro_audio.mp3"))
''',
    "home/Outro_1sec2/Fetching/run_fetch.py": '''"""Outro Fetching: Combined Outro asset fetcher."""
from home.Outro_1sec2.Fetching import audio, text, visual


def run(*args, **kwargs):
    closing = kwargs.get("closing_text", "JazakAllah Khair for watching")
    return {
        "text": text.fetch_outro_text(closing),
        "visual": visual.fetch_outro_visual(kwargs.get("query", "calm mosque night sky")),
        "audio": audio.fetch_outro_audio(closing) if kwargs.get("with_audio") else None,
    }
''',
    "home/Outro_1sec2/Gdrive_Upload/upload_drive.py": '''"""Outro Gdrive Upload wrapper."""
from home.Hadis.Long_3m_to_10m.Gdrive_Upload import upload_drive


def run(*args, **kwargs):
    return upload_drive.run(*args, **kwargs)
''',
    "home/Hadis/Long_3m_to_10m/Fetching/audio.py": '''"""Hadis Long Fetching: Narration audio generator."""
from home.Common import voiceover_helper


def fetch_long_audio(text: str, output_path: str = "tmp/voice_long.mp3"):
    return voiceover_helper.synthesize_narration(text=text, output_audio_path=output_path)


def run(*args, **kwargs):
    return fetch_long_audio(text=kwargs.get("text") or (args[0] if args else ""), output_path=kwargs.get("output_path", "tmp/voice_long.mp3"))
''',
    "home/Hadis/Long_3m_to_10m/Fetching/visual.py": '''"""Hadis Long Fetching: Background video fetcher."""
from Provider import visual_fallback


def fetch_long_visual(query: str = "calm mosque night sky", per_page: int = 5) -> list[dict]:
    return visual_fallback.search_videos_fallback(query=query, per_page=per_page)


def run(*args, **kwargs):
    return fetch_long_visual(query=kwargs.get("query") or (args[0] if args else "calm mosque night sky"), per_page=kwargs.get("per_page", 5))
''',
    "home/Hadis/Long_3m_to_10m/Fetching/word_timing.py": '''"""Hadis Long Fetching: Word timing segment builder."""
from home.Hadis.Long_3m_to_10m.Long_Render import word_swapper


def build_word_timings(text: str, duration_sec: float = 180.0, words_per_segment: int = 5) -> list[dict]:
    segs = word_swapper.build_segments(text, words_per_segment=words_per_segment)
    if not segs:
        return []
    step = max(0.5, float(duration_sec) / len(segs))
    return [
        {"index": i, "text": seg, "start": round(i * step, 2), "end": round((i + 1) * step, 2)}
        for i, seg in enumerate(segs)
    ]


def run(*args, **kwargs):
    text = kwargs.get("text") or (args[0] if args else "")
    return build_word_timings(text=text, duration_sec=kwargs.get("duration_sec", 180.0), words_per_segment=kwargs.get("words_per_segment", 5))
''',
    "home/Hadis/Long_3m_to_10m/Fetching/run_fetch.py": '''"""Hadis Long Fetching: Combined fetch entrypoint."""
from home.Hadis.Long_3m_to_10m.Fetching import hadis_text, visual


def run(*args, **kwargs):
    col = kwargs.get("collection", "bukhari")
    num = int(kwargs.get("hadis_number", 1))
    query = kwargs.get("query", "calm mosque night sky")
    return {
        "hadis": hadis_text.build_trilingual_hadis(collection=col, hadis_number=num),
        "videos": visual.fetch_long_visual(query=query, per_page=kwargs.get("per_page", 5)),
    }
''',
    "home/Hadis/Long_3m_to_10m/Long_Render/Arabi.py": '''"""Hadis Long Render: Arabic text helper."""
from home.Hadis.Long_3m_to_10m.Fetching import Arabi as fetch_mod


def get_arabic_hadis(collection: str = "bukhari", hadis_number: int = 1) -> str:
    data = fetch_mod.fetch_arabi(collection=collection, hadis_number=hadis_number)
    return str(data.get("arabic") or data.get("text") or "").strip()


def run(*args, **kwargs):
    return get_arabic_hadis(collection=kwargs.get("collection", "bukhari"), hadis_number=kwargs.get("hadis_number", 1))
''',
    "home/Hadis/Long_3m_to_10m/Long_Render/English.py": '''"""Hadis Long Render: English text helper."""
from home.Hadis.Long_3m_to_10m.Fetching import English as fetch_mod


def get_english_hadis(source_text: str) -> str:
    return fetch_mod.fetch_english(source_text)


def run(*args, **kwargs):
    return get_english_hadis(source_text=kwargs.get("source_text") or (args[0] if args else ""))
''',
    "home/Hadis/Long_3m_to_10m/Long_Render/Hindi.py": '''"""Hadis Long Render: Hindi text helper."""
from home.Hadis.Long_3m_to_10m.Fetching import Hindi as fetch_mod


def get_hindi_hadis(source_text: str) -> str:
    return fetch_mod.fetch_hindi(source_text)


def run(*args, **kwargs):
    return get_hindi_hadis(source_text=kwargs.get("source_text") or (args[0] if args else ""))
''',
    "home/Hadis/Long_3m_to_10m/Long_Render/Translator.py": '''"""Hadis Long Render: Translation helper."""
from home.Hadis.Long_3m_to_10m.Fetching import Translator as fetch_mod


def run(*args, **kwargs):
    return fetch_mod.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Fetching/Arabi.py": '''"""Hadis Short Fetching: Arabic text wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import Arabi as long_arabi


def run(*args, **kwargs):
    return long_arabi.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Fetching/English.py": '''"""Hadis Short Fetching: English text wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import English as long_english


def run(*args, **kwargs):
    return long_english.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Fetching/Hindi.py": '''"""Hadis Short Fetching: Hindi text wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import Hindi as long_hindi


def run(*args, **kwargs):
    return long_hindi.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Fetching/Translator.py": '''"""Hadis Short Fetching: Translator wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import Translator as long_translator


def run(*args, **kwargs):
    return long_translator.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Fetching/hadis_text.py": '''"""Hadis Short Fetching: Trilingual short hadis builder."""
from home.Hadis.Short_1m_to_3m.Fetching import hadis_short_fetch


def run(*args, **kwargs):
    return hadis_short_fetch.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Fetching/audio.py": '''"""Hadis Short Fetching: Short narration audio helper."""
from home.Common import voiceover_helper


def run(*args, **kwargs):
    return voiceover_helper.synthesize_narration(
        text=kwargs.get("text") or (args[0] if args else ""),
        output_audio_path=kwargs.get("output_audio_path", "tmp/voice_short.mp3"),
    )
''',
    "home/Hadis/Short_1m_to_3m/Fetching/visual.py": '''"""Hadis Short Fetching: Short visual fetcher."""
from home.Hadis.Long_3m_to_10m.Fetching import visual as long_visual


def run(*args, **kwargs):
    return long_visual.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Fetching/word_timing.py": '''"""Hadis Short Fetching: Short word timing builder."""
from home.Hadis.Long_3m_to_10m.Fetching import word_timing as long_timing


def run(*args, **kwargs):
    return long_timing.build_word_timings(
        text=kwargs.get("text") or (args[0] if args else ""),
        duration_sec=kwargs.get("duration_sec", 90.0),
        words_per_segment=kwargs.get("words_per_segment", 4),
    )
''',
    "home/Hadis/Short_1m_to_3m/Fetching/run_fetch.py": '''"""Hadis Short Fetching: Combined fetch entrypoint."""
from home.Hadis.Short_1m_to_3m.Fetching import hadis_short_fetch, visual


def run(*args, **kwargs):
    return {
        "hadis": hadis_short_fetch.fetch_short_hadis(
            collection=kwargs.get("collection", "bukhari"),
            hadis_number=int(kwargs.get("hadis_number", 1)),
            max_chars=int(kwargs.get("max_chars", 450)),
        ),
        "videos": visual.run(query=kwargs.get("query", "peaceful islamic architecture"), per_page=kwargs.get("per_page", 5)),
    }
''',
    "home/Hadis/Short_1m_to_3m/Gdrive_Upload/upload_drive.py": '''"""Hadis Short Gdrive Upload wrapper."""
from home.Hadis.Long_3m_to_10m.Gdrive_Upload import upload_drive


def run(*args, **kwargs):
    return upload_drive.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Short_Render/Arabi.py": '''"""Hadis Short Render: Arabic wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import Arabi as long_arabi


def run(*args, **kwargs):
    return long_arabi.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Short_Render/English.py": '''"""Hadis Short Render: English wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import English as long_english


def run(*args, **kwargs):
    return long_english.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Short_Render/Hindi.py": '''"""Hadis Short Render: Hindi wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import Hindi as long_hindi


def run(*args, **kwargs):
    return long_hindi.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Short_Render/Translator.py": '''"""Hadis Short Render: Translator wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import Translator as long_translator


def run(*args, **kwargs):
    return long_translator.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Short_Render/background_video.py": '''"""Hadis Short Render: Background video selector."""
from home.Hadis.Long_3m_to_10m.Long_Render import background_video as long_bg


def run(*args, **kwargs):
    return long_bg.run(query=kwargs.get("query") or (args[0] if args else "peaceful islamic architecture"), per_page=kwargs.get("per_page", 5))
''',
    "home/Hadis/Short_1m_to_3m/Short_Render/trilingual_overlay.py": '''"""Hadis Short Render: Trilingual overlay builder."""
from home.Hadis.Long_3m_to_10m.Long_Render import trilingual_overlay as long_overlay


def run(*args, **kwargs):
    return long_overlay.run(*args, **kwargs)
''',
    "home/Hadis/Short_1m_to_3m/Short_Render/word_swapper.py": '''"""Hadis Short Render: Word swapper & segment helper."""
from home.Hadis.Long_3m_to_10m.Long_Render import word_swapper as long_swapper


def run(*args, **kwargs):
    return long_swapper.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Fetching/Arabi.py": '''"""Hadis Story Fetching: Arabic wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import Arabi as long_arabi


def run(*args, **kwargs):
    return long_arabi.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Fetching/English.py": '''"""Hadis Story Fetching: English wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import English as long_english


def run(*args, **kwargs):
    return long_english.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Fetching/Hindi.py": '''"""Hadis Story Fetching: Hindi wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import Hindi as long_hindi


def run(*args, **kwargs):
    return long_hindi.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Fetching/Translator.py": '''"""Hadis Story Fetching: Translator wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import Translator as long_translator


def run(*args, **kwargs):
    return long_translator.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Fetching/hadis_text.py": '''"""Hadis Story Fetching: Trilingual story hadis builder."""
from home.Hadis.Story_30s_to_55s.Fetching import hadis_story_fetch


def run(*args, **kwargs):
    return hadis_story_fetch.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Fetching/audio.py": '''"""Hadis Story Fetching: Story narration audio helper."""
from home.Common import voiceover_helper


def run(*args, **kwargs):
    return voiceover_helper.synthesize_narration(
        text=kwargs.get("text") or (args[0] if args else ""),
        output_audio_path=kwargs.get("output_audio_path", "tmp/voice_story.mp3"),
    )
''',
    "home/Hadis/Story_30s_to_55s/Fetching/visual.py": '''"""Hadis Story Fetching: Story visual fetcher."""
from home.Hadis.Long_3m_to_10m.Fetching import visual as long_visual


def run(*args, **kwargs):
    return long_visual.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Fetching/word_timing.py": '''"""Hadis Story Fetching: Story word timing builder."""
from home.Hadis.Long_3m_to_10m.Fetching import word_timing as long_timing


def run(*args, **kwargs):
    return long_timing.build_word_timings(
        text=kwargs.get("text") or (args[0] if args else ""),
        duration_sec=kwargs.get("duration_sec", 40.0),
        words_per_segment=kwargs.get("words_per_segment", 3),
    )
''',
    "home/Hadis/Story_30s_to_55s/Fetching/run_fetch.py": '''"""Hadis Story Fetching: Combined fetch entrypoint."""
from home.Hadis.Story_30s_to_55s.Fetching import hadis_story_fetch, visual


def run(*args, **kwargs):
    return {
        "hadis": hadis_story_fetch.fetch_story_hadis(
            collection=kwargs.get("collection", "bukhari"),
            hadis_number=int(kwargs.get("hadis_number", 1)),
            max_chars=int(kwargs.get("max_chars", 240)),
        ),
        "videos": visual.run(query=kwargs.get("query", "golden hour sky clouds"), per_page=kwargs.get("per_page", 5)),
    }
''',
    "home/Hadis/Story_30s_to_55s/Gdrive_Upload/upload_drive.py": '''"""Hadis Story Gdrive Upload wrapper."""
from home.Hadis.Long_3m_to_10m.Gdrive_Upload import upload_drive


def run(*args, **kwargs):
    return upload_drive.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Story_Render/Arabi.py": '''"""Hadis Story Render: Arabic wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import Arabi as long_arabi


def run(*args, **kwargs):
    return long_arabi.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Story_Render/English.py": '''"""Hadis Story Render: English wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import English as long_english


def run(*args, **kwargs):
    return long_english.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Story_Render/Hindi.py": '''"""Hadis Story Render: Hindi wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import Hindi as long_hindi


def run(*args, **kwargs):
    return long_hindi.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Story_Render/Translator.py": '''"""Hadis Story Render: Translator wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import Translator as long_translator


def run(*args, **kwargs):
    return long_translator.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Story_Render/background_video.py": '''"""Hadis Story Render: Background video selector."""
from home.Hadis.Long_3m_to_10m.Long_Render import background_video as long_bg


def run(*args, **kwargs):
    return long_bg.run(query=kwargs.get("query") or (args[0] if args else "golden hour sky clouds"), per_page=kwargs.get("per_page", 5))
''',
    "home/Hadis/Story_30s_to_55s/Story_Render/trilingual_overlay.py": '''"""Hadis Story Render: Trilingual overlay builder."""
from home.Hadis.Long_3m_to_10m.Long_Render import trilingual_overlay as long_overlay


def run(*args, **kwargs):
    return long_overlay.run(*args, **kwargs)
''',
    "home/Hadis/Story_30s_to_55s/Story_Render/word_swapper.py": '''"""Hadis Story Render: Word swapper & segment helper."""
from home.Hadis.Long_3m_to_10m.Long_Render import word_swapper as long_swapper


def run(*args, **kwargs):
    return long_swapper.run(*args, **kwargs)
''',
}


def main():
    files = {"home/Common/ffmpeg_renderer.py": FFMPEG_SRC, **STUB_FILES}
    for rel, src in files.items():
        encoded = base64.b64encode(src.encode("utf-8")).decode("ascii")
        target = pathlib.Path(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(base64.b64decode(encoded))
    print(f"Successfully updated {len(files)} files.")


if __name__ == "__main__":
    main()
