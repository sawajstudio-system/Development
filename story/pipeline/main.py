import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline.story_pipeline import run_story
if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--topic", default="Sawaj Studio")
    print(run_story(p.parse_args().topic))
