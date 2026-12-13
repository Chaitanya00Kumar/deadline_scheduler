import csv
import os
from datetime import datetime, time, timedelta, date
import workblocks_db_manager as wdb

INDEX_TO_WEEKDAY = [6, 0, 1, 2, 3, 4, 5]
DAY = ['SU', 'MO', 'TU', 'WE', 'TH', 'FR', 'SA']

wb_data_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Wb_data.csv")

if not os.path.exists(wb_data_file):
    with open(wb_data_file, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["SNo", "start_time", "end_time", "(Freq)SuMoTuWeThFrSa"])

dt = datetime(2026, 12, 3, 8, 30)

'''with open(wb_data_file, mode='w', newline='\n') as file:
    writer = csv.writer(file)
    writer.writerow(["2", dt.strftime("%H:%M")])'''

def delete_wb(id:int):
    with open(wb_data_file, mode='r', newline='', encoding='utf-8') as inpfile:
        reader = list(csv.reader(inpfile))
        
    header = reader[0]
        
    rows = reader[1:]

    rows = [row for row in rows if row[0] != str(id)]

    for index, row in enumerate(rows, start=1):
        row[0] = index

    with open(wb_data_file, mode='w', newline='', encoding='utf-8') as outfile:
        writer = csv.writer(outfile)
        writer.writerow(header)
        writer.writerows(rows)

def add_row(start_time:str, end_time:str, freq:str):
    with open(wb_data_file, mode='r', newline='', encoding='utf-8') as infile:
        reader = list(csv.reader(infile))
        next_sno = len(reader)

        new_row = [next_sno, start_time, end_time, freq]

        with open(wb_data_file, mode='a', newline='', encoding='utf-8') as outfile:
            writer = csv.writer(outfile)
            writer.writerow(new_row)

def retrieve_wb_data():
    with open("debug.txt", "w") as log:
        try:
            with open(wb_data_file, mode='r', newline='\n', encoding="utf-8") as file:
                reader = csv.reader(file)
                next(reader)
                rows = []
                for i in reader:
                    rows.append(i)

                log.write(f"ROWS: {rows}\n\n")

                for row in rows:
                    chars = list(row[3].strip())

                    for i, char in enumerate(chars):
                        if char == '1':
                            chars[i] = DAY[i] + " "
                        else:
                            chars[i] = ""

                    row[3] = "".join(chars).strip()

                return rows
        except Exception as e:
            import traceback
            log.write(traceback.format_exc())
            raise
    """with open(wb_data_file, mode='r', newline='\n', encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader)
        rows = []
        for i in reader:
            rows.append(i)

        print("DEBUG rows:", rows)

        for row in rows:
            chars = list(row[3].strip())
            for i, char in enumerate(chars):
                if char == '1':
                    row[3][i] = DAY[i]+" "
                else:
                    row[3][i] = ""

            row[3] = "".join(chars).strip()

        
        return rows"""

def next_three_weeks()->None:
    with open(wb_data_file, mode='r', newline='\n', encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader)

        strt_dates = []
        end_dates = []

        for row in reader:
            strt_time = row[1].strip()
            end_time = row[2].strip()
            freq_code = row[3].strip()

            active_weekdays = {
                INDEX_TO_WEEKDAY[i] for i, flag in enumerate(freq_code) if flag == '1'
            }

            strt_time = datetime.strptime(strt_time, "%H:%M").time()
            end_time = datetime.strptime(end_time, "%H:%M").time()

            for i in range(21):
                curr_date = date.today() + timedelta(days=i)
                if curr_date.weekday() in active_weekdays:
                    start_dt = datetime.combine(curr_date, strt_time)
                    strt_dates.append(start_dt)
                    end_dt = datetime.combine(curr_date, end_time)
                    end_dates.append(end_dt)

    # Have to add blackout times feature

    wdb.clear_base()

    for s,e in zip(strt_dates, end_dates):
        wdb.insert_workblock(start_time=s,end_time=e)
        
    pass

#retrieve_wb_data()

delete_wb(5)