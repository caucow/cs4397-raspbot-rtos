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


def main(args):
    show_gui = False
    for arg in args:
        match arg:
            case "--gui":
                show_gui = True

    print("[INFO] Beep, boop, world!")
    bot = robot_api.Robot()
    cam = cv2.VideoCapture(0)
    cam.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
    cam.set(cv2.CAP_PROP_EXPOSURE, -156)
    img_err, img = cam.read()

    context = TaskContext(bot, cam, img, color_test.ColorResult(0, 0, 0))

    schedule = Schedule(context, 0.067)

    schedule.add(TimeoutTask())
    schedule.add(StartupTask())

    while True:
        try:
            schedule.run_next()
        except TimeoutError as e:
            print(
                "[INFO] Timed out while running schedule, scheduler loop will exit.", e
            )
            break
        except Exception as e:
            print(
                "[ERROR] Exception while running schedule, scheduler loop will exit:",
                type(e),
                e,
            )
            break
        if show_gui and img is not context.image:
            img = context.image
            cv2.putText(
                img,
                f"Color {context.color_result.color_id} {context.color_result.pixel_count}, {context.color_result.midpoint}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 0),
                2,
            )
            cv2.imshow("frame", img)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    print("[INFO] Loop broken, stopping!")
    schedule.clear()
    cam.release()
    cv2.destroyAllWindows()
    bot.reset()
    print("[INFO] Goodbye!")

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
