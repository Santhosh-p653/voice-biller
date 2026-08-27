import sys
from database import init_db
from transcribe import record_audio, transcribe_audio_file
from polly import speak
from agent import process_user_utterance
from reports import generate_daily_report, upload_report_to_s3


def main():
    print("==================================================")
    print("  VOICE-FIRST BILLING ASSISTANT FOR LOCAL SHOPS  ")
    print("==================================================")
    
    # Step 1: Initialize Database
    init_db()

    speak("Voice billing assistant online. Press Enter and speak your items.")

    while True:
        try:
            print("\nOptions: [Enter] Speak | [R] End Day & Export Report | [Q] Quit")
            choice = input("Select: ").strip().lower()

            if choice == "q":
                speak("Shutting down the billing assistant. Goodbye!")
                break
            
            elif choice == "r":
                speak("Generating and uploading today's sales report to cloud storage.")
                report_file = generate_daily_report()
                upload_report_to_s3(report_file)
                speak("Daily report successfully saved and synced.")
                continue

            # Standard voice billing loop
            audio_path = record_audio(duration=5)
            transcript = transcribe_audio_file(audio_path)

            if not transcript:
                speak("I could not hear anything. Please try again.")
                continue

            print(f"\n[Shopkeeper]: \"{transcript}\"")

            # Route through Strands Agent
            agent_response = process_user_utterance(transcript)

            # Verbal feedback confirmation via Polly
            speak(agent_response)

        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"\n[Error occurred]: {e}")


if __name__ == "__main__":
    main()
