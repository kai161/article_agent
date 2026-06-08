from __future__ import annotations

import argparse
import json

from .pipeline import ApolloPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Apollo article pipeline.")
    parser.add_argument("--demo", action="store_true", help="run with built-in demo hot topics")
    parser.add_argument("--hot-provider", choices=("demo", "auto", "live", "cenguigui", "vvhan"), default="demo", help="hot topic provider mode")
    parser.add_argument("--image-provider", choices=("plan", "openai"), default="plan", help="image generation provider")
    parser.add_argument("--image-output-dir", default=None, help="directory for generated image files")
    parser.add_argument("--topic", action="append", default=[], help="custom topic, can be repeated")
    parser.add_argument("--history", action="append", default=[], help="recently used economics model")
    args = parser.parse_args()

    if not args.demo and args.hot_provider == "demo" and not args.topic:
        parser.error("provide --demo, --hot-provider live/auto/cenguigui/vvhan, or at least one --topic")

    hot_provider = "demo" if args.demo else args.hot_provider
    pipeline = ApolloPipeline.from_modes(hot_mode=hot_provider, image_mode=args.image_provider, image_output_dir=args.image_output_dir)
    result = pipeline.run(topics=args.topic or None, used_models=args.history)
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
