#!/usr/bin/env python3
"""AI Smart Video Analyzer - entry point.

Examples:
  python main.py cctv.mp4 --start "2026-12-07 00:00"
  python main.py cctv.mp4 --zones zones.json --vlm
  python main.py cctv.mp4 --start-sec 0 --end-sec 86400     # first 24 hours only
"""
import argparse
import json
import os

from analyzer import analyze
from audio import make_audio
from report import build_narration, build_report


def parse_args():
    p = argparse.ArgumentParser(description="AI Smart Video Analyzer")
    p.add_argument("video")
    p.add_argument("--out", default="results")
    p.add_argument("--model", default="yolov8n.pt", help="yolov8s/m for better accuracy")
    p.add_argument("--start", help='real start time, e.g. "2026-12-07 00:00"')
    p.add_argument("--zones", help="JSON file with banking/recycling zones")
    p.add_argument("--sample-fps", type=float, default=2.0)
    p.add_argument("--motion", type=float, default=2.0, help="static-frame threshold")
    p.add_argument("--conf", type=float, default=0.35)
    p.add_argument("--start-sec", type=float, default=0, help="chunk start (seconds)")
    p.add_argument("--end-sec", type=float, default=0, help="chunk end (0 = till end)")
    p.add_argument("--vlm", action="store_true",
                   help="describe key moments with Claude (needs ANTHROPIC_API_KEY)")
    p.add_argument("--no-audio", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.out, exist_ok=True)

    print("Analyzing video...")
    events, stats = analyze(args)

    with open(os.path.join(args.out, "events.json"), "w") as f:
        json.dump({"stats": stats, "events": events}, f, indent=2)

    report = build_report(events, stats)
    narration = build_narration(events, stats)
    with open(os.path.join(args.out, "report.txt"), "w") as f:
        f.write(report)
    with open(os.path.join(args.out, "narration.txt"), "w") as f:
        f.write(narration)
    print("\n" + report)

    if not args.no_audio:
        audio_path = make_audio(narration, args.out)
        if audio_path:
            print(f"\nAudio saved: {audio_path}")


if __name__ == "__main__":
    main()
