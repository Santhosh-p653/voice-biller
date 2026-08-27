import os
import io
import time
import sounddevice as sd
import soundfile as sf
import boto3
from dotenv import load_dotenv

load_dotenv()

s3 = boto3.client("s3", region_name=os.getenv("AWS_REGION", "us-east-1"))
transcribe = boto3.client("transcribe", region_name=os.getenv("AWS_REGION", "us-east-1"))
BUCKET_NAME = os.getenv("S3_REPORT_BUCKET")


def record_audio(duration: int = 5, sample_rate: int = 16000) -> str:
    """Records audio from microphone and saves to a local wav file."""
    print(f"\n[Recording for {duration} seconds... Speak now]")
    audio_data = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='int16')
    sd.wait()
    print("[Recording complete]")
    
    file_path = "temp_voice_input.wav"
    sf.write(file_path, audio_data, sample_rate)
    return file_path


def transcribe_audio_file(file_path: str) -> str:
    """Uploads temporary wav to S3 and uses Amazon Transcribe to get text."""
    job_name = f"voice_billing_{int(time.time())}"
    s3_key = f"audio_temp/{job_name}.wav"

    s3.upload_file(file_path, BUCKET_NAME, s3_key)
    file_uri = f"s3://{BUCKET_NAME}/{s3_key}"

    transcribe.start_transcription_job(
        TranscriptionJobName=job_name,
        Media={"MediaFileUri": file_uri},
        MediaFormat="wav",
        LanguageCode="en-US"
    )

    while True:
        status = transcribe.get_transcription_job(TranscriptionJobName=job_name)
        job_status = status["TranscriptionJob"]["TranscriptionJobStatus"]
        if job_status in ["COMPLETED", "FAILED"]:
            break
        time.sleep(1)

    # Cleanup temp audio from S3
    s3.delete_object(Bucket=BUCKET_NAME, Key=s3_key)

    if job_status == "COMPLETED":
        transcript_url = status["TranscriptionJob"]["Transcript"]["TranscriptFileUri"]
        import urllib.request
        import json
        with urllib.request.urlopen(transcript_url) as response:
            data = json.loads(response.read().decode())
            transcript = data["results"]["transcripts"][0]["transcript"]
            return transcript.strip()
    
    return ""
