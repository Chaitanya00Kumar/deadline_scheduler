from datetime import datetime, timedelta
import tasks_db_manager as dm
import workblocks_db_manager as wbdm
import uuid
CAP = 120
SPREAD = 2
#Work time blocks

# ---------- TASKS ----------
# (parent_task, task_name, deadline, minutes)
raw_tasks = [
    ("NIE Final Assignment", "Literature Survey", "2026-10-16T23:59:00", 180),
    ("NIE Final Assignment", "Biological Inspiration & Taxonomy Writing", "2026-10-16T23:59:00", 120),
    ("NIE Final Assignment", "Problem Statement & Methodology Writing", "2026-10-16T23:59:00", 120),
    ("NIE Final Assignment", "Applications & Performance Writing", "2026-10-16T23:59:00", 120),
    ("NIE Final Assignment", "Ethics & Sustainability Writing", "2026-10-16T23:59:00", 60),
    ("NIE Final Assignment", "Visual Documentation (Poster) Creation", "2026-10-16T23:59:00", 90),
    ("NIE Final Assignment", "Report Writing", "2026-10-16T23:59:00", 120),
    ("NIE Final Assignment", "Presentation PPT Making", "2026-10-16T23:59:00", 120),
    ("NIE Final Assignment", "Presentation Rehearsal", "2026-10-16T23:59:00", 60),
    ("NIE Assignment Review", "Review All NIE Assignments", "2026-10-16T23:59:00", 90),
    ("NIE Viva Preparation", "NIE Viva Practice Session", "2026-10-17T23:59:00", 120),
    ("FIH Assignment", "Fieldwork Interviews", "2026-10-29T23:59:00", 180),
    ("FIH Assignment", "Participant Observation", "2026-10-29T23:59:00", 120),
]

group_ids = {}   # one shared higher_id per parent task
for parent, name, deadline, mins in raw_tasks:
    if parent not in group_ids:
        group_ids[parent] = str(uuid.uuid4())
    dm.insert_task(group_ids[parent], parent, name,
                   datetime.fromisoformat(deadline), mins)

# ---------- WORK BLOCKS ----------
def add_blocks(day, windows):
    # windows: [((start_hour, start_min), (end_hour, end_min)), ...]
    for (sh, sm), (eh, em) in windows:
        wbdm.insert_workblock(day.replace(hour=sh, minute=sm),
                              day.replace(hour=eh, minute=em))

today = datetime(2026, 10, 10)
add_blocks(today, [((18, 0), (19, 0)), ((21, 30), (23, 0))])
add_blocks(today + timedelta(days=1), [((10, 30), (12, 30)), ((13, 45), (14, 30))])

LAST_DAY = datetime(2026, 10, 18)   # change this to end "rest of the week" earlier or later
day = today + timedelta(days=2)
while day <= LAST_DAY:
    add_blocks(day, [((16, 0), (18, 30)), ((21, 0), (22, 0))])
    day += timedelta(days=1)


work_blocks = wbdm.load_wbs()
#wb_id(0), start_time(1), end_time(2), mins(3)

#Load and Update Tasks(And sort them by deadline)

tasks = dm.load_tasks()
sorted_tasks = sorted(tasks, key= lambda task: task[2])


#(task_name, min_dedicated, deadline, task_id, higher_id)


# to get the work periods in minutes to process easily
work_periods = wbdm.load_wbs()

#for i in work_blocks:
    #work_periods.append(((i[0]-i[1]).total_seconds()/60)*(-1))

# a considerate sort to space same tasks for user (prevent fatigue)
def considerate_sort(o_tasks, CAP, SPREAD):
    tasks = []
    for i in o_tasks:
        tasks.append(i)
    i = 0
    #(task_name(0), min_dedicated(1), deadline(2), task_id(3), higher_id(4))
    while i != len(tasks):
        if tasks[i][1] > CAP:
            tasks.insert(i+1, (tasks[i][0], CAP, tasks[i][2], tasks[i][3], tasks[i][4], tasks[i][5]))
            tasks.insert(i+2+SPREAD, (tasks[i][0], tasks[i][1]-CAP, tasks[i][2], tasks[i][3], tasks[i][4], tasks[i][5]))
            tasks.pop(i)

        else:
            pass

        i += 1

    return tasks


#The meat of the program, the function which assigns tasks to specific work blocks
def nest_tasks(work_blocks, tasks) -> None:
    dupe_workblocks = []
    for i in work_blocks:
        dupe_workblocks.append(list(i))
    nest = {}
    j = 0
    i = 0
    while j != len(tasks): 
        while i != len(dupe_workblocks):
            

            #If the task fits the workblock, we nest it and then update the work block's new timings
            if (dupe_workblocks[i][3]) >= tasks[j][1]:
                nest[(tasks[j][0], tasks[j][1]) ] = (dupe_workblocks[i][1], dupe_workblocks[i][1]+ timedelta(minutes = tasks[j][1]))
                dupe_workblocks[i][1] += timedelta(minutes = tasks[j][1])
                dupe_workblocks[i][3] -= tasks[j][1]
                dm.assign_workblock(tasks[j][3], dupe_workblocks[i][0])
                j += 1
                break
            #wb_id(0), start_time(1), end_time(2), mins(3)  
            #If very task ends up not fitting in any workblock despite being divided in to smaller part, marked overflow
            elif ((((dupe_workblocks[i][1]-dupe_workblocks[i][2]).total_seconds()/60)*(-1)) == 0 and i == len(dupe_workblocks)-1) or (dupe_workblocks[i][1] >= tasks[j][2]):
                    dm.mark_overflow(tasks[j][3])
                    dm.assign_workblock(tasks[j][3], 0)
                    j += 1
                    break

            #(task_name(0), min_dedicated(1), deadline(2), task_id(3), higher_id(4))

            #If the task fits workblock partially, we split it into parts: the one which occupies work block, the task with remaining time
            elif (((dupe_workblocks[i][1]-dupe_workblocks[i][2]).total_seconds()/60)*(-1)) < tasks[j][1]:
                if ((dupe_workblocks[i][1]-dupe_workblocks[i][2]).total_seconds()/60)*(-1) != 0:
                    id_split_one = dm.insert_task(tasks[j][4], tasks[j][5], tasks[j][0], tasks[j][2], ((dupe_workblocks[i][1]-dupe_workblocks[i][2]).total_seconds()/60)*(-1))
                    tasks.insert(j+1, (tasks[j][0], ((dupe_workblocks[i][1]-dupe_workblocks[i][2]).total_seconds()/60)*(-1), tasks[j][2], id_split_one, tasks[j][4], tasks[j][5]))
                    id_split_two = dm.insert_task(tasks[j][4], tasks[j][5], tasks[j][0], tasks[j][2], tasks[j][1]-((dupe_workblocks[i][1]-dupe_workblocks[i][2]).total_seconds()/60)*(-1))
                    tasks.insert(j+2, (tasks[j][0], tasks[j][1]-((dupe_workblocks[i][1]-dupe_workblocks[i][2]).total_seconds()/60)*(-1), tasks[j][2], id_split_two, tasks[j][4], tasks[j][5]))

                    dm.remove_task(tasks[j][3])
                    tasks.pop(j)
                else:
                    i += 1            
                break

            

            else:
                pass


nest_tasks(work_blocks, considerate_sort(sorted_tasks, CAP, SPREAD))

if dm.overflow_in_days(10) == True:
    tasks = dm.load_tasks()
    sorted_tasks = sorted(tasks, key= lambda task: task[2])
    nest_tasks(work_blocks, sorted_tasks)

dm.close_base()
wbdm.close_base()


