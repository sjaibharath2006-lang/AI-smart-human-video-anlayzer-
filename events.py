"""Stores events, avoids duplicates, saves keyframes."""
import os
from collections import defaultdict

import cv2

from config import COOLDOWN, KEYFRAME_MIN_SCORE, WEIGHTS
from utils import stamp
from vlm import describe_frame


class EventLogger:
    def __init__(self, base_time, out_dir, use_vlm=False):
        self.base = base_time
        self.out_dir = out_dir
        self.use_vlm = use_vlm
        self.events = []
        self.per_hour = defaultdict(lambda: defaultdict(int))
        self._last = {}
        os.makedirs(os.path.join(out_dir, "keyframes"), exist_ok=True)

    def emit(self, t, kind, track_id, detail, annotated_frame):
        key = (track_id, kind)
        if key in self._last and t - self._last[key] < COOLDOWN:
            return
        self._last[key] = t

        score = WEIGHTS.get(kind, 1)
        event = {
            "time": stamp(self.base, t),
            "seconds": round(t, 1),
            "kind": kind,
            "person_id": f"P-{track_id}" if track_id is not None else None,
            "detail": detail,
            "score": score,
        }
        if score >= KEYFRAME_MIN_SCORE:
            name = f"{int(t)}_{kind.replace(' ', '_')}.jpg"
            path = os.path.join(self.out_dir, "keyframes", name)
            cv2.imwrite(path, annotated_frame)
            event["keyframe"] = path
            if self.use_vlm:
                event["vlm"] = describe_frame(path, kind)

        self.events.append(event)
        hour = event["time"][:13] if self.base else f"hour {int(t // 3600)}"
        self.per_hour[hour][kind] += 1
