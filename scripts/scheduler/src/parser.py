from scheduler import Task


def parse_file(file) -> list[Task]:
    task_list: list[Task] = []
    task: Task = Task(0, 0, 0, 0, '')
    state: int = 0
    line_count: int = 1

    for line in file:
        line: str = line.strip()

        match state:
            case 0:  # Comment
                if line[0] != '#':
                    raise RuntimeError(f'Comment (\'#\') missing on line {line_count}.')
            case 1:  # Week Day and Time
                weekdays_time: list[str] = line.split(' ', 1)
                if weekdays_time.__len__() != 2:
                    raise RuntimeError(f'Week days and time formatted incorrectly on line {line_count}.')

                # Accounts for 'weekday1-weekday2' and 'weekday'
                weekdays: list[str] = weekdays_time[0].split('-', 1)
                task.start_weekday = task.end_weekday = str_to_weekday(weekdays[0])
                if weekdays.__len__() == 2:
                    task.end_weekday = str_to_weekday(weekdays[1])

                time: list[str] = weekdays_time[1].split(':')
                if time.__len__() != 2:
                    raise RuntimeError(f'Time formatted incorrectly on line {line_count}.')

                time_hours: int = int(time[0])
                if time_hours < 0 or time_hours > 23:
                    raise RuntimeError(f'Hours must be 0-23 on line {line_count}.')
                task.time_hours = time_hours

                time_minutes: int = int(time[1])
                if time_minutes < 0 or time_minutes > 59:
                    raise RuntimeError(f'Minutes must be 0-59 on line {line_count}.')
                task.time_minutes = time_minutes
            case 2:  # Command
                task_list.append(Task(task.start_weekday, task.end_weekday, task.time_hours, task.time_minutes, line))
            case 3:  # Empty Space
                state = -1
            case _:  # Invalid
                raise RuntimeError('Parser indexing has failed.')

        state += 1
        line_count += 1

    return task_list


def str_to_weekday(weekday_str: str) -> int:
    weekday_str = weekday_str.strip().lower()
    match weekday_str:
        case 'mon':
            return 0
        case 'tue':
            return 1
        case 'wed':
            return 2
        case 'thu':
            return 3
        case 'fri':
            return 4
        case 'sat':
            return 5
        case 'sun':
            return 6

    raise ValueError('Weekday is invalid, must be: [mon, tue, wed, thu, fri, sat, sun]')
