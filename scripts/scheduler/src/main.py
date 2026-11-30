import sys

from parser import parse_file
from scheduler import Task, run_scheduler

if __name__ == '__main__':
    # Always 1 argument by default (the program name)
    if sys.argv.__len__() == 1:
        raise RuntimeError('No file provided.')

    file_name: str = sys.argv[1]
    file = open(file_name, 'r')

    try:
        task_list: list[Task] = parse_file(file)
    finally:
        file.close()

    run_scheduler(task_list)
