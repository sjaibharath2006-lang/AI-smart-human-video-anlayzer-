"""Settings you can tune for your camera and use case."""

VEHICLES = {"car", "motorcycle", "bicycle", "bus", "truck"}
DEVICES = {"cell phone": "using mobile", "laptop": "using laptop"}
RECYCLE_OBJECTS = {"bottle", "cup", "can", "backpack", "handbag"}

# Importance score per event kind (higher = shown first in the report)
WEIGHTS = {
    "running": 4, "banking": 5, "recycling": 3,
    "using mobile": 2, "using laptop": 2,
    "car": 2, "motorcycle": 2, "bicycle": 2, "bus": 2, "truck": 2,
    "person": 1,
}

COOLDOWN = 60.0          # seconds before the same person repeats the same event
RUN_SPEED = 1.5          # body-heights per second that counts as "running"
KEYFRAME_MIN_SCORE = 3   # save a snapshot for events with this score or higher
VLM_MODEL = "claude-sonnet-5-5"
