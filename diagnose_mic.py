import speech_recognition as sr

def list_microphones():
    print("Writing mics to mic_list.txt...")
    mics = sr.Microphone.list_microphone_names()
    with open("mic_list.txt", "w") as f:
        for i, mic in enumerate(mics):
            f.write(f"MIC_INDEX_{i}: {mic}\n")

def test_mic():
    r = sr.Recognizer()
    with sr.Microphone(device_index=18) as source:
        print(f"\nTesting Mic Index 1 ({sr.Microphone.list_microphone_names()[1]})...")
        print("RECORDING RAW AUDIO for 5 seconds... SPEAK NOW!")
        r.adjust_for_ambient_noise(source, duration=1) # Short calibrate
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            print("Audio captured.")
            # Check amplitude
            data = audio.get_raw_data()
            import audioop
            rms = audioop.rms(data, 2) # Width=2 for 16-bit
            max_amp = audioop.max(data, 2)
            print(f"Audio Analysis - RMS: {rms}, Max Amplitude: {max_amp}")
            
            if max_amp < 100:
                print("FAIL: Audio is basically silent.")
            else:
                print("PASS: Audio signal detected.")
                try:
                    text = r.recognize_google(audio)
                    print(f"Recognized: '{text}'")
                except:
                    print("Could not recognize text, but audio was present.")
                    
        except sr.WaitTimeoutError:
            print("FAILED: Listening timed out (No speech detected)")

if __name__ == "__main__":
    list_microphones()
    test_mic()
