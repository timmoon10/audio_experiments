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
            self.audio_data = self.record_audio()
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
    ) -> np.ndarray:
        samples_per_frame = int(frame_interval * self.sample_rate)

        # Whether space key is being pressed
        space_pressed = False

        def on_press(key: pynput.keyboard.Key) -> None:
            """Callback for key presses"""
            nonlocal space_pressed
            if key == pynput.keyboard.Key.space:
                space_pressed = True

        def on_release(key: pynput.keyboard.Key) -> None:
            """Callback for key releases"""
            nonlocal space_pressed
            if key == pynput.keyboard.Key.space:
                space_pressed = False

        # Record audio while space is pressed
        listener = pynput.keyboard.Listener(on_press=on_press, on_release=on_release)
        try:
            listener.start()

            # Wait until space is pressed
            print("Hold down SPACE to record.")
            while not space_pressed:
                time.sleep(0.025)
            print("Recording...")

            # Capture audio frames
            frames = []
            while space_pressed:
                frame = sounddevice.rec(
                    samples_per_frame,
                    samplerate=self.sample_rate,
                    channels=self.channels,
                    dtype="float32",
                )
                sounddevice.wait()
                frames.append(frame)

        finally:
            listener.stop()

        # Construct full audio data by concatenating frames
        audio = np.concatenate(frames, axis=0)
        print(f"Recorded {audio.shape[0] / self.sample_rate} seconds...")

        return audio

    def play_audio(self) -> None:

        # Return immediately if there is no audio
        if self.audio_data is None:
            print("No audio data")
            return

        # Play audio
        print(f"Playing {self.audio_data.shape[0] / self.sample_rate} seconds...")
        sounddevice.play(self.audio_data, self.sample_rate)
        sounddevice.wait()
