import audio_experiments


def main() -> None:

    # Construct user interface
    runner = audio_experiments.Runner()

    # Main loop
    runner.run()


if __name__ == "__main__":
    main()
