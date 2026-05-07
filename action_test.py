import time

import color_test
from schedule_test import TaskContext, Task
from robot_api import Robot


class StartupTask(Task):
    """
    Executes once on startup to initialize the bot and demonstrate the program
    is running. Could double as a calibration loop.
    """

    def __init__(self):
        super().__init__(0.010)

    def on_start(self, schedule, context: TaskContext) -> None:
        schedule.remove(self)
        schedule.add(UpdateTask())
        context.bot.turn_towards(360)
        return super().on_start(schedule, context)

    def on_tick(self, schedule, context: TaskContext) -> None:
        if (
            self.ticks > 5
            and abs(context.bot.get_motor_state().va) <= Robot.ROTATION_RATE
        ):
            schedule.remove(self)
        return super().on_tick(schedule, context)

    def on_stop(self, schedule, context: TaskContext) -> None:
        schedule.add(ImageCaptureTask())
        schedule.add(ImageProcessTask())
        schedule.add(ColorChoiceTask())
        return super().on_stop(schedule, context)


class TimeoutTask(Task):
    """
    Checks the clock to stop execution if the program has been running for too
    long without explicit input.
    """

    def __init__(self):
        super().__init__(0.001)

    def on_tick(self, schedule, context: TaskContext) -> None:
        if context.last_user_input + 30 < time.monotonic():
            raise TimeoutError()
        return super().on_tick(schedule, context)


class UpdateTask(Task):
    """
    Updates the motor state to advance towards a target set by other tasks.
    """

    def __init__(self):
        super().__init__(0.010)

    def on_tick(self, schedule, context: TaskContext) -> None:
        context.bot.update(schedule.hyper_period)
        return super().on_tick(schedule, context)


class ImageCaptureTask(Task):
    """
    Uses the camera to capture one frame and store it in the task context.
    """

    def __init__(self):
        super().__init__(0.005)

    def on_tick(self, schedule, context: TaskContext) -> None:
        err, img = context.camera.read()
        if err:
            context.image = img
        else:
            raise IOError("Camera failed to capture image")
        return super().on_tick(schedule, context)


class ImageProcessTask(Task):
    """
    Combines the task of locating and counting colors. This is an expensive
    operation but should still be completed in a short enough time to prevent
    other tasks from completing late.
    """

    def __init__(self):
        super().__init__(0.030)

    def on_tick(self, schedule, context: TaskContext) -> None:
        context.color_result = color_test.count_colors(context.image)
        return super().on_tick(schedule, context)


class ColorChoiceTask(Task):
    """
    Decides which color task should be scheduled based on the visible color.
    """
    def __init__(self):
        super().__init__(0.001)
        self.color_tasks = [
            IdleTask(),
            RedTask(),
            GreenTask(),
            BlueTask(),
            YellowTask(),
            MagentaTask(),
            CyanTask()
        ]
        self.last_color = -1

    def on_tick(self, schedule, context: TaskContext) -> None:
        color_result = context.color_result
        if color_result.pixel_count < 100:
            self.choose_color(schedule, 0)
        else:
            self.choose_color(schedule, color_result.color_id)
        return super().on_tick(schedule, context)

    def choose_color(self, schedule, color_id: int) -> None:
        if self.last_color != -1:
            schedule.remove(self.color_tasks[self.last_color])
        self.last_color = color_id
        schedule.add(self.color_tasks[color_id])


class IdleTask(Task):
    """
    Do nothing and wait for a command.

    Or... maybe do something useful anyways.
    """

    def __init__(self):
        super().__init__(0.005)

    def on_tick(self, schedule, context: TaskContext) -> None:
        key1_pressed = context.bot.read_key1()
        ir_value = context.bot.read_ir_reader()
        while len(context.message_queue) > 0:
            context.message_queue.popleft()

        return super().on_tick(schedule, context)


class GreenTask(Task):
    """
    Execute a task to rotate the bot towards the color.
    """

    def __init__(self):
        super().__init__(0.005)

    def on_tick(self, schedule, context: TaskContext) -> None:
        return super().on_tick(schedule, context)


class BlueTask(Task):
    """
    Execute a task to move the bot sideways to center the color.
    """

    def __init__(self):
        super().__init__(0.005)

    def on_tick(self, schedule, context: TaskContext) -> None:
        return super().on_tick(schedule, context)


class RedTask(Task):
    """
    Execute a task to rotate the bot 180 degrees from the color.
    """

    def __init__(self):
        super().__init__(0.005)

    def on_tick(self, schedule, context: TaskContext) -> None:
        return super().on_tick(schedule, context)


class YellowTask(Task):
    """
    Not required, but we have a yellow block.
    Makes the bot scream.
    Like Explosions and Fire, the bot hates yellow.
    """

    def __init__(self):
        super().__init__(0.005)

    def on_start(self, schedule, context: TaskContext) -> None:
        return super().on_start(schedule, context)

    def on_stop(self, schedule, context: TaskContext) -> None:
        return super().on_stop(schedule, context)


class CyanTask(Task):
    """
    Placeholder if wanted.
    """

    def __init__(self):
        super().__init__(0.005)


class MagentaTask(Task):
    """
    Placeholder if wanted.
    """

    def __init__(self):
        super().__init__(0.005)
