import os
import boto3
import soundfile as sf
import sounddevice as sd
from dotenv import load_dotenv

load_dotenv()

polly_client = boto3.client("polly", region_name=os.getenv("AWS_REGION", "us-east-1"))


def speak(text: str, voice_id: str = "Joanna"):
    """Converts text to speech using Amazon Polly and plays it immediately."""
    print(f"[Polly Voice]: {text}")
    try:
        response = polly_client.synthesize_speech(
            Text=text,
            OutputFormat="ogg_vorbis",
            VoiceId=voice_id,
            Engine="neural"
        )

        audio_stream = response.get("AudioStream")
        if audio_stream:
            temp_file = "temp_output.ogg"
            with open(temp_file, "wb") as f:
                f.write(audio_stream.read())

            data, fs = sf.read(temp_file)
            sd.play(data, fs)
            sd.wait()
            
            if os.path.exists(temp_file):
                os.remove(temp_file)
    except Exception as e:
        print(f"Polly Error: {e}")
