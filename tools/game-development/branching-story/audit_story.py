"""Read-only ending audit, adapted from the existing play_cli --audit."""
import argparse
from pathlib import Path

from story_engine import Story, discover_endings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--story", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        story = Story.from_file(args.story)
        reachable = discover_endings(story)
        all_endings = {key for key, node in story.nodes.items() if node["ending"]}
        print("Fins accessibles :", len(reachable), "/", len(all_endings))
        for key in sorted(reachable):
            print("-", story.nodes[key]["ending"])
        return 0 if reachable == all_endings else 1
    except (OSError, ValueError, TypeError) as error:
        parser.exit(2, "Aventure indisponible : " + str(error) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
