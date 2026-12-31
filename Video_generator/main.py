import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipelines.long_hadees_video import run as run_long
from pipelines.short_hadees_video import run as run_short
from pipelines.story_hadees_video import run as run_story


def main() -> None:
    parser = argparse.ArgumentParser(description="Sawajstudio Hadees Video Generator")
    parser.add_argument("--type", choices=["short", "long", "story"], required=True)
    args = parser.parse_args()
    {"short": run_short, "long": run_long, "story": run_story}[args.type]()


if __name__ == "__main__":
    main()
