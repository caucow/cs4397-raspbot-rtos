import cv2
import sys

import robot_api

import color_test
from schedule_test import TaskContext, Schedule
from action_test import (
    StartupTask,
    TimeoutTask,
    UpdateTask,
    ImageProcessTask,
    ColorChoiceTask,
    IdleTask,
    GreenTask,
    BlueTask,
    RedTask,
    YellowTask,
)


def main():
    print("[INFO] Beep, boop, world!")
    bot = robot_api.Robot()
    cam = cv2.VideoCapture(0)
    img_err, img = cam.read()

    context = TaskContext(bot, cam, img, color_test.ColorResult(0, 0, 0))

    schedule = Schedule(context, 0.067)

    schedule.add(TimeoutTask())
    schedule.add(StartupTask())

    while True:
        try:
            schedule.run_next()
        except TimeoutError as e:
            print("[INFO] Timed out while running schedule, scheduler loop will exit.", e)
            break
        except Exception as e:
            print(
                "[ERROR] Exception while running schedule, scheduler loop will exit:",
                type(e),
                e,
            )
            break

    print("[INFO] Loop broken, stopping!")
    schedule.clear()
    cam.close()
    bot.reset()
    print("[INFO] Goodbye!")

    return 0


if __name__ == "__main__":
    sys.exit(main())
