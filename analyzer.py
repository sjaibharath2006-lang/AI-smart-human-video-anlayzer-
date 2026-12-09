"""Reads the video, tracks objects, and feeds detections to the activity rules."""
import json
import time
from collections import defaultdict
from datetime import datetime, timedelta

import cv2
import numpy as np
from ultralytics import YOLO

from activities import ActivityDetector
from config import VEHICLES
from events import EventLogger


def analyze(args):
    model = YOLO(args.model)
    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit(f"Cannot open {args.video}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = max(1, int(fps / args.sample_fps))
    base = datetime.fromisoformat(args.start) if args.start else None

    zones = []
    if args.zones:
        with open(args.zones) as f:
            zones = json.load(f)

    logger = EventLogger(base, args.out, use_vlm=args.vlm)
    detector = ActivityDetector(zones)

    first_idx = int(args.start_sec * fps)
    end_idx = int(args.end_sec * fps) if args.end_sec else total_frames
    if first_idx:
        cap.set(cv2.CAP_PROP_POS_FRAMES, first_idx)
    idx = first_idx

    seen = defaultdict(set)  # class -> unique track ids
    prev_gray = None
    processed = skipped = 0
    t0 = time.time()

    while idx < end_idx and cap.grab():
        if idx % step == 0:
            ok, frame = cap.retrieve()
            if not ok:
                break
            t = idx / fps

            # Motion gate: skip static frames (big speed-up on long footage)
            gray = cv2.cvtColor(cv2.resize(frame, (160, 90)), cv2.COLOR_BGR2GRAY)
            moved = prev_gray is None or np.mean(cv2.absdiff(gray, prev_gray)) > args.motion
            prev_gray = gray
            if not moved:
                skipped += 1
                idx += 1
                continue

            res = model.track(frame, persist=True, tracker="bytetrack.yaml",
                              conf=args.conf, verbose=False)[0]
            processed += 1

            dets = []
            for b in res.boxes:
                name = res.names[int(b.cls)]
                tid = int(b.id) if b.id is not None else None
                dets.append((name, tid, b.xyxy[0].tolist()))
                if tid is not None:
                    seen[name].add(tid)

            detector.process(t, dets, frame.shape, logger, res.plot())

            if processed % 200 == 0:
                span = max(1, end_idx - first_idx)
                print(f"  {(idx - first_idx) / span:6.1%} | analyzed {processed}, "
                      f"skipped {skipped} static | {len(logger.events)} events | "
                      f"{time.time() - t0:.0f}s")
        idx += 1

    cap.release()
    duration = timedelta(seconds=int((min(idx, end_idx) - first_idx) / fps))
    stats = {
        "video": args.video.split("/")[-1],
        "duration": str(duration),
        "frames_analyzed": processed,
        "frames_skipped_static": skipped,
        "unique_people": len(seen["person"]),
        "unique_vehicles": {k: len(v) for k, v in seen.items() if k in VEHICLES},
        "other_objects": {k: len(v) for k, v in seen.items()
                          if k not in VEHICLES and k != "person"},
        "per_hour": {h: dict(c) for h, c in sorted(logger.per_hour.items())},
    }
    return logger.events, stats
