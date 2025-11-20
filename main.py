"""Main entry point for Hotel Room Service Agent."""
from src.cli import HotelRoomServiceCLI
import sys

if __name__ == "__main__":
    try:
        cli = HotelRoomServiceCLI()
        cli.run()
    except KeyboardInterrupt:
        print("\nGoodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)