import argparse
import json
from 12_mode_story.02_story_runner import run_story
from 13_mode_short.02_short_runner import run_short
from 14_mode_long.02_long_runner import run_long


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", default="story", choices=["story", "short", "long"])
    args = parser.parse_args()
    runners = {"story": run_story, "short": run_short, "long": run_long}
    print(json.dumps(runners[args.mode](), ensure_ascii=False))


if __name__ == "__main__":
    main()
