from datetime import datetime, timedelta
import tasks_db_manager as dm
import workblocks_db_manager as wbdm
#Work time blocks

def run_scheduler_pipeline(CAP:int, SPREAD:int) -> None:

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

    def run_scheduler() -> None:
        # ---------- WORK BLOCKS ----------
        work_blocks = wbdm.load_wbs()
        #wb_id(0), start_time(1), end_time(2), mins(3)


        # ---------- TASKS ----------
        # (parent_task, task_name, deadline, minutes)
        #(task_name, min_dedicated, deadline, task_id, higher_id)
        tasks = dm.load_tasks()

        #Load and Update Tasks(And sort them by deadline)
        sorted_tasks = sorted(tasks, key= lambda task: task[2])

        dm.reset_overflowed()
        nest_tasks(work_blocks, considerate_sort(sorted_tasks, CAP, SPREAD))


        if dm.overflow_in_days(10) == True:
            tasks = dm.load_tasks()
            sorted_tasks = sorted(tasks, key= lambda task: task[2])
            dm.reset_overflowed()
            nest_tasks(work_blocks, sorted_tasks)


    run_scheduler()

    def combiner():
        tasks = dm.combiner_pull()
        #loading id0, higher_id1, task_name2, mins_dedicated3, deadline4, workblock_id5, parent_task_name6
        #inserting higher_id, parent_task_name, task_name, deadline, mins_dedicated
        #removing task_id
        i = 0
        while i < len(tasks)-1:
            if tasks[i][1] == tasks[i+1][1] and tasks[i][2] == tasks[i+1][2] and tasks[i][5] == tasks[i+1][5]:
                dm.update_time(task_id=tasks[i][0], mins_dedicated= tasks[i][3]+tasks[i+1][3])
                dm.remove_task(tasks[i+1][0])
                tasks.pop(i+1)
            else:
                i += 1

    combiner()



#dm.close_base()
#wbdm.close_base()


