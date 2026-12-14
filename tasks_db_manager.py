import sqlite3 as sq
import os
import uuid
from datetime import datetime
from collections import defaultdict


db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scheduler.db")
conn = sq.connect(db_path, check_same_thread=False)
cursor = conn.cursor()
wb_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workblocks.db")
cursor.execute("ATTACH DATABASE ? AS wb_db", (wb_path,))

#if __name__ == "__main__":
cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY,
        higher_id TEXT,
        parent_task_name TEXT,
        task_name TEXT NOT NULL,
        deadline TEXT NOT NULL,
        mins_dedicated INTEGER NOT NULL,
        overflowed INTEGER NOT NULL DEFAULT 0,
        completed INTEGER NOT NULL DEFAULT 0,
        workblock_id INTEGER NOT NULL,
        completed_at TEXT
    )
""")

def insert_task(higher_id, parent_task_name, task_name, deadline, mins_dedicated)->int:

    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO tasks (higher_id, parent_task_name, task_name, deadline, mins_dedicated, overflowed, completed, completed_at, workblock_id)
        VALUES (?, ?, ?, ?, ?, 0, 0, 0, 0)
    """, (higher_id, parent_task_name, task_name, deadline.isoformat(), mins_dedicated))
    conn.commit()
    lastid = cursor.lastrowid
    #conn.close()
    return lastid

def load_tasks()-> list:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, higher_id, task_name, mins_dedicated, deadline, parent_task_name
            FROM tasks
            WHERE completed = 0 AND datetime(deadline) >= datetime('now')
        """)
        rows = cursor.fetchall()

        tasks = []
        for row in rows:
            task_id, higher_id, task_name, mins_dedicated, deadline_str, parent_task_name = row
            deadline = datetime.fromisoformat(deadline_str)
            tasks.append((task_name, mins_dedicated, deadline, task_id, higher_id, parent_task_name))
            #(task_name, min_dedicated, deadline, task_id, higher_id, parent_task_name)
            #conn.close()
        return tasks

def reset_overflowed()-> None:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE tasks
            SET overflowed = 0
            WHERE overflowed = 1
            """)
        conn.commit()

def mark_completed(task_id, mins_dedicated)->None:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE tasks
            SET completed = 1, completed_at = ?
            WHERE id = ?
        """, (mins_dedicated, task_id))
        conn.commit()

        cursor.execute("""
            UPDATE wb_db.workblocks
            SET start_time = datetime(start_time, '+' || ? || ' minutes')
            WHERE id = (
                SELECT workblock_id
                FROM tasks
                WHERE id = ?)""", (mins_dedicated, task_id))
        conn.commit()
        #conn.close()

def assign_workblock(task_id, workblock_id)->None:
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE tasks
        SET workblock_id = ?
        WHERE id = ?
        """, (workblock_id, task_id))
    conn.commit()

def mark_overflow(task_id)->None:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE tasks
            SET overflowed = 1
            WHERE id = ?
        """, (task_id,))
        conn.commit()
        #conn.close()

def remove_task(task_id)->None:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM tasks
            WHERE id = ?
        """, (task_id,))
        conn.commit()
        #conn.close()

def overflow_in_days(days_ahead: int) -> bool:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 1
            FROM tasks
            WHERE overflowed = 1 AND datetime(deadline) <= datetime('now', ? || ' days')
            LIMIT 1
        """, (days_ahead,))
        row = cursor.fetchone()
        return row is not None

def get_workblock_time():
      cursor = conn.cursor()
      cursor.execute("""
          SELECT *
          FROM tasks
          JOIN wb_db.workblocks
          ON tasks.workblock_id = wb_db.workblocks.id
          """)
      rows = cursor.fetchall()
      return rows

def fetch_display_content():
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            t.id,
            t.parent_task_name,
            t.task_name,
            t.mins_dedicated,
            wb.id,
            wb.start_time,
            wb.end_time
        FROM tasks AS t
        JOIN wb_db.workblocks AS wb
            ON t.workblock_id = wb.id
        WHERE t.completed = 0
        ORDER BY wb.start_time
    """)
    rows = cursor.fetchall()

    arranged = defaultdict(list)

    for row in rows:
        start = datetime.fromisoformat(row[5])
        end = datetime.fromisoformat(row[6])

        start = f"{start.strftime('%H:%M')} - {start.strftime('%d/%m/%Y')}"
        end = f"{end.strftime('%H:%M')} - {end.strftime('%d/%m/%Y')}"

        workblock_key = (row[4], start, end) 
        arranged[workblock_key].append((row[0], row[1], row[2], row[3]))

    return arranged

def overflow_lists():
    cursor = conn.cursor()

    #within 10 days
    cursor.execute("""SELECT id, parent_task_name, task_name, deadline
                        FROM tasks
                        WHERE overflowed = 1
                        AND datetime(deadline) <= datetime('now', '+10 days')
                        AND datetime(deadline) >= datetime('now')
                        AND completed = 0""")

    wiin10 = cursor.fetchall()

    cursor.execute("""SELECT id, parent_task_name, task_name, deadline
                        FROM tasks
                        WHERE overflowed = 1
                        AND datetime(deadline) > datetime('now', '+10 days')
                        AND completed = 0""")

    af10 = cursor.fetchall()

    cursor.execute("""SELECT id, parent_task_name, task_name, deadline
                        FROM tasks
                        WHERE completed = 0
                        AND datetime(deadline) < datetime('now')""")

    missed = cursor.fetchall()

    return wiin10, af10, missed

def get_table_data():
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks")

    columns = [col[0] for col in cursor.description]
    rows = cursor.fetchall()

    return columns, rows

def update_task_cell(id: int, column_name: str, value: str) -> str:
    cursor = conn.cursor()
    EDITABLE_COLUMNS = {
        "parent_task_name",
        "task_name",
        "deadline",
        "mins_dedicated",
        "overflowed",
        "completed",
        "workblock_id",
        "completed_at",
    }
    
    INT_COLUMNS = {"mins_dedicated", "overflowed", "completed", "workblock_id"}
    NOT_NULL_COLUMNS = {"task_name", "deadline", "mins_dedicated", "overflowed", "completed", "workblock_id"}

    value = value.strip()

    if column_name in EDITABLE_COLUMNS:
        if value != "":
            if column_name in INT_COLUMNS:
                try:
                    value = int(value)
                except ValueError:
                    raise ValueError("Expected an integer")
            if column_name == "deadline":
                value = value

        cursor.execute(f"UPDATE tasks SET {column_name} = ? WHERE id = ?", (value, id))
        conn.commit()

def combiner_pull()-> list:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, higher_id, task_name, mins_dedicated, deadline, workblock_id, parent_task_name
            FROM tasks
            WHERE completed = 0 AND datetime(deadline) >= datetime('now')
        """)
        rows = cursor.fetchall()

        tasks = []
        for row in rows:
            task_id, higher_id, task_name, mins_dedicated, deadline_str, workblock_id, parent_task_name = row
            deadline = datetime.fromisoformat(deadline_str)
            tasks.append((
                            task_id,
                            higher_id,
                            task_name,
                            mins_dedicated,
                            deadline,
                            workblock_id,
                            parent_task_name
                        ))
            #(task_name, min_dedicated, deadline, task_id, higher_id, parent_task_name)
            #conn.close()
        return tasks

def update_time(task_id, mins_dedicated):
     cursor = conn.cursor()
     cursor.execute("""
             UPDATE tasks
             SET mins_dedicated = ?
             WHERE id = ?
             """, (mins_dedicated, task_id))
     conn.commit()
    

def close_base() -> None:
    conn.close()
 

conn.commit()
#conn.close()