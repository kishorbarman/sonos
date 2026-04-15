"""Entry point for `python -m sonotui`."""

from sonotui.app import SonotuiApp


def main():
    app = SonotuiApp()
    app.run()


if __name__ == "__main__":
    main()
