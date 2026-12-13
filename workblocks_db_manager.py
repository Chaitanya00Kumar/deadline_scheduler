import sqlite3 as sq
import os
import uuid
from datetime import datetime


db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workblocks.db")
conn = sq.connect(db_path)
cursor = conn.cursor()

#if __name__ == "__main__":
cursor.execute("""
    CREATE TABLE IF NOT EXISTS workblocks (
        id INTEGER PRIMARY KEY,
        start_time TEXT NOT NULL,
        end_time TEXT NOT NULL,
        mins INTEGER NOT NULL
    )
""")

def insert_workblock(start_time, end_time)->None:

    mins = int((end_time - start_time).total_seconds() / 60)
    start_time = start_time.isoformat()
    end_time = end_time.isoformat()

    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO workblocks (start_time, end_time, mins)
        VALUES (?, ?, ?)
    """, (start_time, end_time, mins))
    conn.commit()

def load_wbs() -> list:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, start_time, end_time, mins
            FROM workblocks
        """)
        rows = cursor.fetchall()

        workblocks = []

#         work_blocks = [
#     (datetime(2026,8,14,16,30), datetime(2026,8,14,19,0)),   # 4:30pm-7pm
#     (datetime(2026,8,14,21,0), datetime(2026,8,14,22,0)),   # 9pm-10pm
# ]
        for row in rows:
            wb_id, start_time, end_time, mins = row
            start_time = datetime.fromisoformat(start_time)
            end_time = datetime.fromisoformat(end_time)
            workblocks.append((wb_id, start_time, end_time, mins))
        return workblocks

def remove_task(id)->None:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM workblocks
            WHERE id = ?
        """, (id,))
        conn.commit()

def get_table_data():
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM workblocks")

    columns = [col[0] for col in cursor.description]
    rows = cursor.fetchall()

    return columns, rows

def update_task_cell(id: int, column_name: str, value: str) -> str:
    cursor = conn.cursor()
    EDITABLE_COLUMNS = {
        "start_time",
        "end_time"
    }

    value = value.strip()

    if column_name in EDITABLE_COLUMNS:
        if value != "":
            try:
                value = int(value)
                value = datetime.fromisoformat(value)
            except ValueError:
                pass
            

        cursor.execute(f"UPDATE tasks SET {column_name} = ? WHERE id = ?", (value, id))
        conn.commit()

        cursor.execute("SELECT * FROM workblocks WHERE id = ?", (id))
        vals = cursor.fetchall()
        vals[3] = vals[2]-vals[1]
        cursor.execute(f"UPDATE tasks SET mins = ? WHERE id = ?", (vals[3], id))

def clear_base() -> None:
    cursor = conn.cursor()
    cursor.execute("DELETE FROM workblocks")
    conn.commit

def close_base() -> None:
    conn.close()

conn.commit()