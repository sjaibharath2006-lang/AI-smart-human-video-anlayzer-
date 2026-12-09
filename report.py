"""Builds the written report and the short narration for audio."""
from collections import defaultdict


def build_report(events, stats):
    lines = [
        "AI SMART VIDEO ANALYSIS REPORT", "=" * 32,
        f"Video: {stats['video']}   Duration: {stats['duration']}",
        f"Frames analyzed: {stats['frames_analyzed']} "
        f"(static frames skipped: {stats['frames_skipped_static']})",
        "", "OVERVIEW",
        f"- Unique people tracked (anonymous IDs): {stats['unique_people']}",
    ]
    for kind, n in stats["unique_vehicles"].items():
        lines.append(f"- {kind}s seen: {n}")
    for kind, n in stats["other_objects"].items():
        lines.append(f"- other object '{kind}': {n}")

    counts = defaultdict(int)
    for e in events:
        counts[e["kind"]] += 1
    lines += ["", "ACTIVITY COUNTS"]
    lines += [f"- {k}: {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])]

    lines += ["", "MOST IMPORTANT EVENTS (highest score first)"]
    top = sorted(events, key=lambda e: (-e["score"], e["seconds"]))[:30]
    for e in top:
        who = f" [{e['person_id']}]" if e["person_id"] else ""
        lines.append(f"- {e['time']}  {e['kind'].upper()}{who}: {e['detail']}")
        if e.get("vlm"):
            lines.append(f"    AI note: {e['vlm']}")

    lines += ["", "HOUR-BY-HOUR TIMELINE"]
    for hour, c in stats["per_hour"].items():
        lines.append(f"- {hour}: " + ", ".join(f"{k} x{v}" for k, v in c.items()))
    return "\n".join(lines)


def build_narration(events, stats):
    parts = [f"Analysis of {stats['video']}, duration {stats['duration']}. "
             f"I tracked {stats['unique_people']} different people."]
    for kind, n in stats["unique_vehicles"].items():
        parts.append(f"{n} {kind}s were seen.")
    top = sorted(events, key=lambda e: (-e["score"], e["seconds"]))[:10]
    if top:
        parts.append("The most important events were:")
        for e in top:
            who = f" by {e['person_id']}" if e["person_id"] else ""
            parts.append(f"At {e['time']}, {e['kind']}{who}.")
    else:
        parts.append("No important events were detected.")
    return " ".join(parts)
