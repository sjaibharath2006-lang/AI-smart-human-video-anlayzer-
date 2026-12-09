"""Rules that turn detections into activities:
running, using mobile/laptop, vehicles, and zone-based banking/recycling."""
from collections import defaultdict, deque

import numpy as np

from config import DEVICES, RECYCLE_OBJECTS, RUN_SPEED, VEHICLES
from utils import overlap_area


class ActivityDetector:
    def __init__(self, zones):
        self.zones = zones
        self.hist = defaultdict(lambda: deque(maxlen=8))  # track -> (t, cx, cy, h)
        self.dwell_start = {}
        self.dwell_last = {}

    def process(self, t, dets, frame_shape, logger, annotated):
        """dets = list of (class_name, track_id, [x1, y1, x2, y2])."""
        H, W = frame_shape[:2]

        for name, tid, box in dets:
            if name != "person" or tid is None:
                continue
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            h = max(1.0, box[3] - box[1])
            self.hist[tid].append((t, cx, cy, h))

            self._running(t, tid, cx, cy, h, logger, annotated)
            self._devices(t, tid, box, dets, logger, annotated)
            self._zones(t, tid, cx, box, dets, W, H, logger, annotated)

        for name, tid, _ in dets:
            if name in VEHICLES and tid is not None:
                logger.emit(t, name, tid, f"{name} detected", annotated)

    # --- individual rules -------------------------------------------------
    def _running(self, t, tid, cx, cy, h, logger, annotated):
        old = self.hist[tid][0]
        dt = t - old[0]
        if dt >= 0.8:
            speed = np.hypot(cx - old[1], cy - old[2]) / h / dt
            if speed > RUN_SPEED:
                logger.emit(t, "running", tid,
                            f"speed {speed:.1f} body-heights/s", annotated)

    def _devices(self, t, tid, box, dets, logger, annotated):
        for name, _, dbox in dets:
            if name in DEVICES and overlap_area(box, dbox) > 0:
                logger.emit(t, DEVICES[name], tid,
                            f"{DEVICES[name]} near person", annotated)

    def _zones(self, t, tid, cx, box, dets, W, H, logger, annotated):
        for z in self.zones:
            zb = [z["box"][0] * W, z["box"][1] * H, z["box"][2] * W, z["box"][3] * H]
            inside = zb[0] <= cx <= zb[2] and zb[1] <= box[3] <= zb[3]
            key = (tid, z["name"])
            if inside:
                self.dwell_start.setdefault(key, t)
                self.dwell_last[key] = t
                stay = t - self.dwell_start[key]
                if stay >= z.get("min_seconds", 10):
                    extra = ""
                    if z["kind"] == "recycling" and any(
                            d[0] in RECYCLE_OBJECTS and overlap_area(zb, d[2]) > 0
                            for d in dets):
                        extra = " (carrying recyclable item)"
                    logger.emit(t, z["kind"], tid,
                                f"at '{z['name']}' for {stay:.0f}s{extra}", annotated)
            elif key in self.dwell_last and t - self.dwell_last[key] > 3:
                self.dwell_start.pop(key, None)
