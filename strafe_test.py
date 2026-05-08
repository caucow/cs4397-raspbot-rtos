import sys
import time

import robot_api


def main(args):
    bot = robot_api.Robot()
    bot.move_relative(-150, 0, 0)
    start = time.monotonic()
    end = start + 5
    period = 0.1
    while time.monotonic() < end:
        bot.update(period)
        time.sleep(period)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
