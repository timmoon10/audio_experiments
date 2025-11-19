import traceback

class Runner:

    def do_action(self, name: str, options: str = "") -> None:
        if name in ("help",):
            print(
                "Options: help, exit"
            )
            return

        # Unknown action
        if options:
            print(f"Could not run {name}={options}")
        else:
            print(f"Could not run {name}")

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
