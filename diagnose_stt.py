import speech_recognition as sr
import pyaudio

print("=== Microphone Diagnostic ===")
print(f"Speech Recognition Version: {sr.__version__}")
print(f"PyAudio Version: {pyaudio.__version__}")

print("\n--- Available Microphones ---")
for index, name in enumerate(sr.Microphone.list_microphone_names()):
    print(f"Microphone with name \"{name}\" found for `Microphone(device_index={index})`")

print("\n--- Testing Recognition (Google) ---")
r = sr.Recognizer()
try:
    with sr.Microphone() as source:
        print("Adjusting for ambient noise... (Please wait)")
        r.adjust_for_ambient_noise(source, duration=1)
        print(f"Energy threshold set to: {r.energy_threshold}")
        print("Say something now! (Listening for 5 seconds)")
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            print("Audio captured. Sending to Google...")
            try:
                text = r.recognize_google(audio)
                print(f"SUCCESS! You said: '{text}'")
            except sr.UnknownValueError:
                print("FAILURE: Google Speech Recognition could not understand audio")
            except sr.RequestError as e:
                print(f"FAILURE: Could not request results from Google Speech Recognition service; {e}")
        except sr.WaitTimeoutError:
            print("FAILURE: Listening timed out while waiting for phrase to start")
except Exception as e:
    print(f"CRITICAL ERROR trying to access microphone: {e}")

print("\n=== End Diagnostic ===")
