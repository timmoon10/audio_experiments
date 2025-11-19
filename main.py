import audio_experiments.runner


def main() -> None:

    # Construct user interface
    runner = audio_experiments.runner.Runner()

    # Main loop
    runner.run()


if __name__ == "__main__":
    main()
