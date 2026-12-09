from textual.app import App, ComposeResult
from textual.widgets import TabbedContent, TabPane, Label, Button, DataTable, Input, ListItem, ListView, MaskedInput, Checkbox, RadioButton, RadioSet
from textual.screen import ModalScreen
from textual.containers import Vertical, Horizontal
from textual.validation import Validator, ValidationResult
import tasks_db_manager as tdb
import workblocks_db_manager as wdb
import wb_data
from datetime import datetime
import scheduler_pipeline as scp

LOCKED_COLUMNS = {"id", "higher_id", "mins"}

def format_iso_human(iso_str: str) -> str:
    dt = datetime.fromisoformat(iso_str)
    return dt.strftime("%b %d, %Y at %I:%M %p")

class EditCellModal(ModalScreen[str|None]):
    def __init__(self, column_name: str, current_val: str):
        super().__init__()
        self.column_name = column_name
        self.current_value = current_val

    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label(f"Edit [bold]{self.column_name}[/bold] (Esc to cancel):")
            yield Input(value=self.current_value, id="cell-input")

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.dismiss(event.value)

    def on_key(self, event) -> None:
        if event.key == "escape":
            self.dismiss(None)

class TableTab(TabPane):
    def __init__(self, title:str, db_module, id:str|None):
        super().__init__(title, id=id)
        self.db = db_module
        #db_module = self.db

    def refresh_table(self):
        columns, rows = self.db.get_table_data()
        table = self.query_one(DataTable)
        table.clear()
        for row in rows:
            row_values = [str(val) if val is not None else "" for val in row]
            table.add_row(*row_values, key=str(row[0]))

    def on_data_table_cell_selected(self, event: DataTable.CellSelected) -> None:
        column_name = str(event.cell_key.column_key.value)

        if column_name in LOCKED_COLUMNS:
            return

        task_id = int(event.cell_key.row_key.value)

        def save_edit(new_val: str | None) -> None:
            if new_val is None:
                return

            try:
                self.db.update_task_cell(task_id, column_name, new_val)
                print(f"{task_id, column_name, new_val}")
                self.refresh_table()
            except ValueError:
                pass

        self.app.push_screen(EditCellModal(column_name, str(event.value)), save_edit)


    def compose(self) -> ComposeResult:
        yield DataTable()

    def on_mount(self) -> None:
        columns, rows = self.db.get_table_data()
        table = self.query_one(DataTable)
        for col in columns:
            table.add_column(col, key=col)
        for row in rows:
            row_values = [str(val) if val is not None else "" for val in row]
            table.add_row(*row_values, key=str(row[0]))

class TimeValidator(Validator):
    def validate(self, value:str) -> ValidationResult:
        try:
            if len(value) != 5:
                return self.failure("Time must be in HH:MM format.")
            datetime.strptime(value, "%H:%M")
            return self.success()
        except ValueError:
            return self.failure("Enter time in 24 hour format (00:00 to 23:59).")

class AddWorkBlock(ModalScreen[str|None]):
    def compose(self) -> ComposeResult:
        with Vertical(id="dialouge"):
            yield Label("Add Workblock")

            yield Label("Start time (HH:MM)")
            yield MaskedInput(template="99:99", id="start-time", placeholder="HH:MM", validators=[TimeValidator()])

            yield Label("End time (HH:MM)")
            yield MaskedInput(template="99:99", id="end-time", placeholder="HH:MM", validators=[TimeValidator()])

            with Horizontal():
                yield Checkbox(label="Sunday", value=False, id="Sun")
                yield Checkbox(label="Monday", value=False, id="Mon")
                yield Checkbox(label="Tuesday", value=False, id="Tue")
                yield Checkbox(label="Wednesday", value=False, id="Wed")
                yield Checkbox(label="Thursday", value=False, id="Thu")
                yield Checkbox(label="Friday", value=False, id="Fri")
                yield Checkbox(label="Saturday", value=False, id="Sat")

            with Horizontal():
                yield Button(label="Add", variant="primary", id="confirm")
                yield Button(label="Cancel", variant="error", id='cancel')

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == 'cancel':
            self.dismiss(None)

        if event.button.id == 'confirm':
            wdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
            start = self.query_one('#start-time', MaskedInput).value
            end = self.query_one('#end-time', MaskedInput).value

            days = [self.query_one(f"#{day}", Checkbox).value for day in wdays]
            freq = "".join("1" if day==True else "0" for day in days)

            data = [start, end, freq]

            self.dismiss(data)

class CSVEditPane(TabPane):
    DEFAULT_CSS = """
    CSVEditPane ListView {
        width: 100%;
        height: 1fr;
    }

    CSVEditPane ListItem {
        width: 100%;
        height: auto;
        padding: 0 1;
        margin-bottom: 1;
    }

    CSVEditPane Horizontal {
        width: 100%;
        height: 1;
        align-vertical: middle;
    }

    CSVEditPane Label {
        width: 1fr;
        height: 1;
        content-align: left middle;
        margin-right: 2;
    }

    CSVEditPane Button {
        min-width: 6;
        width: auto;
        height: 1;
        border: none;
        border-top: none;
        border-bottom: none;
        padding: 0 1;
    }
    """

    def __init__(self, title:str, func_module, id:str|None):
            super().__init__(title, id=id)
            self.func = func_module

    def compose(self) -> ComposeResult:
        yield Button(label="ADD", variant="primary", compact=True, id="add-btn")
        yield ListView()
        

    def on_mount(self) -> None:
        rows = self.func.retrieve_wb_data()
        list_view = self.query_one(ListView)
        for item in rows:
            elements = []
            for element in item:
                elements.append(Label(str(element.strip()), classes="wb-cell"))
            elements.append(Button(label="DEL", variant="error", name=str(item[0]), classes="wb-del-btn", compact=True, id="del-btn"))

            list_view.append(ListItem(Horizontal(*elements)))

    def refresh_wb_list(self) -> None:
        rows = self.func.retrieve_wb_data()
        list_view = self.query_one(ListView)
        list_view.clear()
        for item in rows:
            elements = []
            for element in item:
                elements.append(Label(str(element.strip()), classes="wb-cell"))
            elements.append(Button(label="DEL", variant="error", name=str(item[0]), classes="wb-del-btn", compact=True, id="del-btn"))

            list_view.append(ListItem(Horizontal(*elements)))

        self.func.next_three_weeks()

    def handle_new_wb(self, result):
        if result != None:
            self.func.add_row(result[0], result[1], result[2])
            self.refresh_wb_list()


    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "add-btn":
            #self.add_workblock()
            self.app.push_screen(AddWorkBlock(), self.handle_new_wb)

        elif event.button.id == "del-btn":
            self.func.delete_wb(int(event.button.name))
            self.refresh_wb_list()

#-------------TAB 2------------------------------------------

class SchedulerSettings(ModalScreen[str|None]):
    def compose(self) -> ComposeResult:
        with Horizontal():
            with Vertical():
                yield Label("SPREAD")
                yield Label("""Adjust the when a same task should be performed""")
                yield Label("""after a different task.""")
                yield RadioSet(
                    "0", "1", "2", "3", "4", id="spread"
                )

            with Vertical():
                yield Label("CAP")
                yield Label("Adjust the maximum time you will spend on a task.")
                yield RadioSet(
                    "60min", "120min", "180min", id="cap"
                )

        yield Button(label="Done", id="done")

    def on_button_pressed(self, event: Button.Pressed) -> None:
            if event.button.id == "done":
                results = []
                spread_obj = self.query_one("#spread", RadioSet)
                cap_obj = self.query_one("#cap", RadioSet)
                spread_val = str(spread_obj.pressed_button.label) if spread_obj.pressed_button else "1"
                cap_val = str(cap_obj.pressed_button.label) if cap_obj.pressed_button else "60min"
                results.append(spread_val)
                results.append(cap_val)

                print("DONE CLICKED")
                print("RESULTS:", results)
                self.dismiss(results)

class SchedulerShow(TabPane):

    DEFAULT_CSS = """
        SchedulerShow ListView {
            height: 1fr;
        }

        SchedulerShow ListItem {
            height: auto;
            padding: 0;
            margin: 0;
        }

        SchedulerShow Vertical {
            height: auto;
        }

        SchedulerShow Label {
            height: 1;
            margin: 0;
        }

        SchedulerShow Checkbox {
            height: auto;
            margin: 0;
            padding: 0;
        }

        .wb-heading {
            text-style: bold;
            color: cyan;
        }
        """

    def __init__(self, title:str, func_module, id:str|None):
            super().__init__(title, id=id)
            self.func = func_module

    def compose(self) -> ComposeResult:
        yield Button(label="re-calculate", variant="warning", id="re-calc", compact=True)
        yield ListView(id="schedule")
        yield ListView(id="overflows")

    def refresh_view(self) -> None:
            data = self.func.fetch_display_content()
            list_view = self.query_one("#schedule", ListView)
            list_view.clear()
            overflow_list = self.query_one("#overflows", ListView)
            wiin10, af10, missed = self.func.overflow_lists()
            overflow_list.clear()
            
            for key, tasks in data.items():
                block = []
                block.append(Label(f"━━━━{key[1]} to {key[2]}━━━━", id=f"wb-{str(key[0])}"))
    
                for task in tasks:
                    block.append(Checkbox(label=f"{task[1]} -- {task[2]} - Minutes dedicated: {task[3]}", id=f"tsk-{str(task[0])}"))
    
                list_view.append(ListItem(Vertical(*block)))

            overflow_list.append(Label("[red]URGENT OVERFLOWS[/red]"))
            if len(wiin10) > 0:
                overflow_list.append(Label("It is reccomended to add more workblocks to ensure no overflows within 10 days and to make sure these tasks get done on time."))
                for item in wiin10:
                    overflow_list.append(Label(f"[red]ID: {item[0]} - {item[1]} - {item[2]} deadline: {format_iso_human(item[3])}[/red]"))

            else:
                overflow_list.append(Label("None"))

            overflow_list.append(Label("[yellow]NON-URGENT OVERFLOWS[/yellow]"))
            if len(af10) > 0:
                for item in af10:
                    overflow_list.append(Label(f"[yellow]ID: {item[0]} - {item[1]} - {item[2]} deadline: {format_iso_human(item[3])}[/yellow]"))
            else:
                            overflow_list.append(Label("None"))

            overflow_list.append(Label("MISSED DEADLINES"))
            if len(missed) > 0:
                for item in missed:
                    overflow_list.append(Label(f"ID: {item[0]} - {item[1]} - {item[2]} deadline: {format_iso_human(item[3])}"))
            else:
                            overflow_list.append(Label("None"))

    def on_mount(self) -> None:

        self.refresh_view()

    def re_calc(self, results) -> None:
        spread = int(results[0])
        cap = int(results[1].replace("min", ""))

        scp.run_scheduler_pipeline(cap, spread)
        self.refresh_view()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "re-calc":
            
            self.app.push_screen(SchedulerSettings(), self.re_calc)
            



                


class MainTUI(App):
    def compose(self) -> ComposeResult:
        with Horizontal():
            with TabbedContent("Tab1", "Tab2", "Tab3"):
                with TabPane("Tab1"):
                    yield Label("T1")
                with TabPane("Tab2"):
                    with TabbedContent("Schedule View"):
                        yield SchedulerShow(title="Schedule Viewer", func_module=tdb, id="schedule-view")
                with TabPane("Tab3"):
                    #yield TableTab("Database Editor", id="db-tab")
                    with TabbedContent("Db_Editor"):
                        yield TableTab(title="Tasks Database", db_module=tdb, id="tdb-tab")
                    #with TabbedContent("Db_Editor"):
                        yield TableTab(title="Workblocks Database", db_module=wdb, id="wdb-tab")
                        yield CSVEditPane(title="Workblocks", func_module=wb_data, id="wb-data-tab")

        yield Button("Quit", id="quit", variant="error", compact=True)
                

    def on_mount(self) -> None:
        wb_data.next_three_weeks()

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "quit":
            wdb.close_base()
            tdb.close_base()
            self.exit()


if "__main__" == __name__:
    MainTUI().run()