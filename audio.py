"""Turns the narration text into an audio file."""
import os


def make_audio(text, out_dir):
    """Offline TTS with pyttsx3; falls back to gTTS (needs internet)."""
    try:
        import pyttsx3

        path = os.path.join(out_dir, "report_audio.wav")
        engine = pyttsx3.init()
        engine.save_to_file(text, path)
        engine.runAndWait()
        return path
    except Exception:
        try:
            from gtts import gTTS

            path = os.path.join(out_dir, "report_audio.mp3")
            gTTS(text).save(path)
            return path
        except Exception as e:
            print(f"Audio generation failed: {e}")
            return None
