from collections import deque
import time
from numpy import ndarray

from robot_api import Robot
from color_test import ColorResult


class TaskContext:
    def __init__(
        self,
        bot: Robot,
        camera,
        image: ndarray,
        color_result: ColorResult,
    ):
        self.bot = bot
        self.camera = camera
        self.image = image
        self.color_result = color_result
        self.last_user_input = time.monotonic()
        self.message_queue = deque()


class Task:
    def __init__(self, deadline: float):
        self.deadline = deadline
        self.ticks = 0

    def on_tick(self, schedule, context: TaskContext) -> None:
        pass

    def on_start(self, schedule, context: TaskContext) -> None:
        pass

    def on_stop(self, schedule, context: TaskContext) -> None:
        pass


class ScheduleError(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)


class Schedule:
    def __init__(self, context: TaskContext, hyper_period: float):
        self.context = context
        self.hyper_period = hyper_period
        self.next_phase = time.monotonic()
        self.next_task = 0
        self.tasks = deque()
        self.hyper_deadline = 0

    def run_next(self):
        if len(self.tasks) == 0:
            # self.next_phase = time.monotonic() + self.hyper_period
            # time.sleep(self.hyper_period)
            # return
            raise ScheduleError("Schedule is empty")

        cur_time = time.monotonic()

        if self.next_task >= len(self.tasks):
            self.next_task = 0
            wait_time = self.next_phase - cur_time
            if wait_time < 0:
                print(
                    "[WARN] Hyperperiod of schedule overrun by:",
                    format(-wait_time, ".3f"),
                )
            else:
                time.sleep(wait_time)
            cur_time = time.monotonic()
            self.next_phase = cur_time + self.hyper_period

        task = self.tasks[self.next_task]
        self.__execute_task(cur_time, task)
        self.next_task += 1

    def __execute_task(self, cur_time: float, task: Task):
        task.ticks += 1
        task.on_tick(self, self.context)
        end_time = time.monotonic()
        exe_time = end_time - cur_time

        if exe_time > task.deadline:
            print(
                "[WARN] Task execution time was longer than its deadline; expected vs actual:",
                type(task),
                format(task.deadline, ".3f"),
                format(exe_time, ".3f"),
            )

    def add(self, task: Task):
        self.tasks.append(task)
        print("[INFO] Added task:", type(task))

        try:
            task.on_start(self, self.context)
        except Exception as e:
            print(
                "[ERROR] Exception while adding and starting task:",
                type(task),
                type(e),
                e,
            )
            raise ScheduleError("Could not add task.")

        self.hyper_deadline += task.deadline

        if self.hyper_deadline > self.hyper_period:
            print(
                "[WARN] Schedule deadline is greater than hyperperiod, overrun may occur!",
                self.hyper_period,
                self.hyper_deadline,
            )

    def remove(self, task: Task):
        length = len(self.tasks)
        self.tasks.remove(task)
        if len(self.tasks) == length:
            return
        print("[INFO] Removed task:", type(task))

        self.hyper_deadline -= task.deadline

        try:
            task.on_stop(self, self.context)
        except Exception as e:
            print(
                "[ERROR] Exception while stopping and removing task:",
                type(task),
                type(e),
                e,
            )
            raise ScheduleError("Could not remove task.")


    def clear(self):
        while len(self.tasks) > 0:
            task = self.tasks.popleft()
            self.hyper_deadline -= task.deadline
            try:
                task.on_stop(self, self.context)
            except Exception as e:
                print(
                    "[ERROR] Exception while stopping task:",
                    type(task),
                    type(e),
                    e
                )
