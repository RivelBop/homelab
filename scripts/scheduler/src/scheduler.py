import subprocess
from datetime import datetime
from time import sleep


class Task:
    start_weekday: int
    end_weekday: int
    time_hours: int
    time_minutes: int
    command: str

    def __init__(self, start_weekday: int, end_weekday: int, time_hours: int, time_minutes: int, command: str):
        self.start_weekday = start_weekday
        self.end_weekday = end_weekday
        self.time_hours = time_hours
        self.time_minutes = time_minutes
        self.command = command


def run_scheduler(task_list: list[Task]):
    task_dict: dict[tuple, list[Task]] = {}
    for task in task_list:
        weekday: int = task.start_weekday
        while True:
            task_list_key: tuple = (weekday, task.time_hours, task.time_minutes)
            task_list_value: list[Task] = task_dict.get(task_list_key, [])

            task_list_value.append(task)
            if not task_list_key in task_dict:
                task_dict[task_list_key] = task_list_value

            if weekday == task.end_weekday:
                break

            weekday += 1
            if weekday > 6:
                weekday = 0

    previous_time_minutes: int = -1
    while True:
        # Prevent the loop from hogging performance
        current_time_minutes: int = datetime.now().minute
        while previous_time_minutes == current_time_minutes:
            sleep(1)
            current_time_minutes = datetime.now().minute
        previous_time_minutes = current_time_minutes

        # Get the current list of tasks to complete
        current_task_list: list[Task] = task_dict.get(
            (datetime.now().weekday(), datetime.now().hour, current_time_minutes), [])

        # Run the command each task has
        for task in current_task_list:
            subprocess.run(task.command, shell=True)
