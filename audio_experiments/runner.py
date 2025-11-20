import dataclasses
import time
import traceback
from typing import Optional

import numpy as np
import pynput.keyboard
import sounddevice


@dataclasses.dataclass
class Runner:

    sample_rate: int = 44100
    channels: int = 1
    audio_data: Optional[np.ndarray] = None

    def run(self) -> None:

        # Main program loop
        while True:
            try:

                # Get user response
                response = input("> ")

                # Parse response
                if "=" in response:
                    name, options = response.split("=", 1)
                else:
                    name, options = response, ""
                name = name.strip()
                options = options.strip()

                # Perform action
                if name in ("exit", "quit", "q"):
                    break
                if name in ("help", "h", ""):
                    self.do_action("help")
                    continue
                self.do_action(name, options)

            except Exception:
                # Print stack trace if we get an error
                print("Invalid action")
                traceback.print_exc()
                self.do_action("help")

    def do_action(self, name: str, options: str = "") -> None:

        # Help message
        if name in ("help",):
            print(
                "Options: help, exit, "
                "record, play"
            )
            return

        # Record audio
        if name in ("record", "capture"):
            audio = self.record_audio()
            if audio is not None:
                self.audio_data = audio
            return

        # Play audio
        if name in ("play",):
            self.play_audio()
            return

        # Unknown action
        if options:
            print(f"Could not run {name}={options}")
        else:
            print(f"Could not run {name}")

    def record_audio(
        self,
        frame_interval: float = 2,
    ) -> Optional[np.ndarray]:

        # Whether space key is being pressed
        space_pressed = False

        # Audio data
        audio_chunks = []
        audio = None

        def on_key_press(key: pynput.keyboard.Key) -> None:
            """Callback for key presses"""
            nonlocal space_pressed, audio_chunks
            if key == pynput.keyboard.Key.space and not space_pressed:
                space_pressed = True
                audio_chunks = []
                print("Recording...")

        def on_key_release(key: pynput.keyboard.Key) -> None:
            """Callback for key releases"""
            nonlocal space_pressed, audio_chunks, audio
            if key == pynput.keyboard.Key.space and space_pressed:
                space_pressed = False
                audio = np.concatenate(audio_chunks, axis=0)
                audio_chunks = []
                audio_length = audio.shape[0] / self.sample_rate
                print(f"Recorded {audio_length:.3f} seconds...")

        def input_stream_callback(indata: np.ndarray, *args) -> None:
            """Callback for audio device stream"""
            nonlocal audio_chunks
            if space_pressed:
                audio_chunks.append(indata.copy())

        # Context managers
        key_listener = pynput.keyboard.Listener(
            on_press=on_key_press,
            on_release=on_key_release,
        )
        audio_input_stream = sounddevice.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype="float32",
            callback=input_stream_callback,
        )

        # Enable audio recording until we recieve line from stdin
        with audio_input_stream, key_listener:
            print("Hold down SPACE to record. Press ENTER to finish.")
            input()

        return audio

    def play_audio(self) -> None:

        # Return immediately if there is no audio
        if self.audio_data is None:
            print("No audio data")
            return

        # Play audio
        audio_length = self.audio_data.shape[0] / self.sample_rate
        print(f"Playing {audio_length:.3f} seconds...")
        sounddevice.play(self.audio_data, self.sample_rate)
        sounddevice.wait()
