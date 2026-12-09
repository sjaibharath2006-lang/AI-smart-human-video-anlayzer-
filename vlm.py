"""Optional: ask Claude to describe an important snapshot (needs ANTHROPIC_API_KEY)."""
import base64

from config import VLM_MODEL


def describe_frame(path, kind):
    try:
        import anthropic

        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        msg = anthropic.Anthropic().messages.create(
            model=VLM_MODEL,
            max_tokens=200,
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {
                    "type": "base64", "media_type": "image/jpeg", "data": data}},
                {"type": "text", "text":
                    f"A detector flagged '{kind}'. In 2 sentences, describe what "
                    "the people are doing, the objects involved, and whether the "
                    "flag looks correct. Do not identify anyone by name."},
            ]}],
        )
        return msg.content[0].text.strip()
    except Exception as e:  # never stop the analysis because of the API
        return f"(VLM unavailable: {e})"
