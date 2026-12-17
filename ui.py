import os
import platform
import subprocess
import tkinter as tk
from tkinter import messagebox

from control import translate_list
from main import main_function

is_mac = platform.system() == "Darwin"  # OS判別

EXCEL_RESERVED_NAMES = {"仕様書", "timetable"} | {str(i) for i in range(8, 26)}
EXCEL_INVALID_CHARS = set('[]:*?/\\')


def open_file_with_os(file_path):
    system_name = platform.system()
    if system_name == "Darwin":
        subprocess.run(["open", file_path], check=True)
    elif system_name == "Windows":
        os.startfile(file_path)  # type: ignore[attr-defined]
    else:
        subprocess.run(["xdg-open", file_path], check=True)


class MainPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        label = tk.Label(self, text="Main Page", font=("Helvetica", 35))
        label.pack(expand=True)

        button = tk.Button(
            self,
            text="作成開始",
            font=("Helvetica", 15),
            padx=20,
            pady=8,
            command=lambda: controller.show_frame("SportListPage"),
        )
        button.pack(pady=(0, 60))


class Input_SportNamePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.rule_var = tk.BooleanVar(value=True)

        self.title_label = tk.Label(self, text="種目名入力", font=("Helvetica", 35))
        self.title_label.pack(pady=(60, 25))

        self.entry = tk.Entry(self, font=("Helvetica", 20), width=22)
        self.entry.pack(pady=10)
        self.entry.bind("<Return>", lambda _e: self.save_sport_name())

        self.rule_check = tk.Checkbutton(
            self,
            text="初戦ルールを適用する（選択した種目間で初戦重複を回避）",
            variable=self.rule_var,
            font=("Helvetica", 13),
        )
        self.rule_check.pack(pady=(15, 5))

        note_label = tk.Label(
            self,
            text="※5年生ルールは設定に関わらず全種目に適用されます",
            font=("Helvetica", 11),
            fg="#555555",
        )
        note_label.pack(pady=(0, 10))

        self.error_label = tk.Label(self, text="", font=("Helvetica", 12), fg="red")
        self.error_label.pack(pady=5)

        button_area = tk.Frame(self)
        button_area.pack(pady=20)

        back_button = tk.Button(
            button_area,
            text="戻る",
            width=10,
            command=lambda: controller.show_frame("SportListPage"),
        )
        back_button.pack(side="left", padx=10)

        next_button = tk.Button(
            button_area,
            text="決定",
            width=10,
            command=self.save_sport_name,
        )
        next_button.pack(side="left", padx=10)

    def on_show(self):
        self.error_label.config(text="")
        self.entry.delete(0, tk.END)
        sport = self.controller.editing_sport
        if sport["name"]:
            self.entry.insert(0, sport["name"])
        self.rule_var.set(sport.get("apply_first_match_rule", True))
        self.entry.focus_set()

    def save_sport_name(self):
        sport_name = self.entry.get().strip()
        if not sport_name:
            self.error_label.config(text="種目名を入力してください")
            return

        if len(sport_name) > 31:
            self.error_label.config(text="種目名は31文字以内で入力してください")
            return

        if any(ch in EXCEL_INVALID_CHARS for ch in sport_name):
            self.error_label.config(text="使用できない記号([ ] : * ? / \\)が含まれています")
            return

        if sport_name in EXCEL_RESERVED_NAMES:
            self.error_label.config(text=f"「{sport_name}」は使用できません")
            return

        editing_index = self.controller.editing_index
        for idx, sport in enumerate(self.controller.sports):
            if idx != editing_index and sport["name"] == sport_name:
                self.error_label.config(text=f"「{sport_name}」は既に登録されています")
                return

        self.controller.editing_sport["name"] = sport_name
        self.controller.editing_sport["apply_first_match_rule"] = self.rule_var.get()
        self.controller.show_frame("class_main")


class Input_class_listPage(tk.Frame):
    def __init__(
        self,
        parent,
        controller,
        title,
        name,
        target_list,
        max_select,
        bg,
        next_page,
        prev_page,
        first_state,
        complete_command=None,
        restrict_to_main=False,
    ):
        super().__init__(parent)
        self.controller = controller
        self.name = name
        self.target_list = target_list
        self.max_select = max_select
        self.bg = bg
        self.next_page = next_page
        self.prev_page = prev_page
        self.first_state = first_state
        self.default_bg = self.cget("bg")
        self.complete_command = complete_command
        self.restrict_to_main = restrict_to_main
        self.class_buttons = {}
        self.all_selected = False

        top_area = tk.Frame(self)
        top_area.pack(fill="x")

        label = tk.Label(self, text=title, font=("Helvetica", 35))
        label.pack(pady=(25, 10))

        self.count_label = tk.Label(self, text="", font=("Helvetica", 13))
        self.count_label.pack(pady=(0, 10))

        grid_area = tk.Frame(self)
        grid_area.pack(expand=True)

        class_type = ["A", "E", "S", "C", "M"]

        for row in range(5):
            for column, letter in enumerate(class_type):
                text = f"{row + 1}{letter}"

                class_button = tk.Button(grid_area, text=text, width=5, height=2)
                self.class_buttons[(row, column)] = class_button
                class_button.config(
                    command=lambda r=row, c=column, b=class_button: self.toggle_class(r, c, b)
                )
                class_button.grid(row=row, column=column, padx=5, pady=5)

        bottom_area = tk.Frame(self)
        bottom_area.pack(pady=25)

        back_button = tk.Button(
            bottom_area,
            text="戻る",
            width=8,
            command=lambda: controller.show_frame(self.prev_page),
        )
        back_button.pack(side="left", padx=8)

        if self.max_select != 3:
            self.all_selected = False
            self.toggle_button = tk.Button(
                bottom_area, text="全選択", width=8, command=self.toggle_all
            )
            self.toggle_button.pack(side="left", padx=8)
        else:
            self.toggle_button = None

        self.next_button = tk.Button(
            bottom_area,
            text="完了",
            width=8,
            command=self.move_next,
            state=first_state,
        )
        self.next_button.pack(side="left", padx=8)

    def _set_button_color(self, button, selected):
        color = self.bg if selected else self.default_bg
        if is_mac:
            button.config(highlightbackground=color)
        else:
            button.config(bg=color)

    def _update_status(self):
        count = len(self.target_list)
        if self.max_select != 3:
            self.count_label.config(text=f"選択中: {count} / 25 クラス（8クラス以上で完了）")
            self.all_selected = count == 25
            if self.toggle_button is not None:
                self.toggle_button.config(text="全解除" if self.all_selected else "全選択")
            self.next_button.config(state="normal" if count >= 8 else "disabled")
        else:
            self.count_label.config(text=f"選択中: {count} / 最大 3 クラス（任意）")
            self.next_button.config(state="normal")

    def toggle_class(self, r, c, b):
        address = (r + 1) * 10 + (c + 1)

        if self.restrict_to_main and address not in self.controller.editing_sport["class_list"]:
            return

        if address in self.target_list:
            self.target_list.remove(address)
            self._set_button_color(b, False)
        else:
            if len(self.target_list) < self.max_select:
                self.target_list.append(address)
                self._set_button_color(b, True)

        self._update_status()

    def toggle_all(self):
        if not self.all_selected:
            self.target_list.clear()
            for row in range(5):
                for column in range(5):
                    address = (row + 1) * 10 + (column + 1)
                    self.target_list.append(address)
                    self._set_button_color(self.class_buttons[(row, column)], True)
        else:
            self.target_list.clear()
            for button in self.class_buttons.values():
                self._set_button_color(button, False)

        self._update_status()

    def move_next(self):
        if self.complete_command is not None:
            self.complete_command()
        self.controller.show_frame(self.next_page)

    def set_target_list(self, target_list):
        self.target_list = target_list

    def on_show(self):
        main_classes = set(self.controller.editing_sport["class_list"])
        if self.restrict_to_main:
            filtered = [c for c in self.target_list if c in main_classes]
            if len(filtered) != len(self.target_list):
                self.target_list[:] = filtered

        for (row, col), button in self.class_buttons.items():
            address = (row + 1) * 10 + (col + 1)
            if self.restrict_to_main and address not in main_classes:
                button.config(state="disabled")
                self._set_button_color(button, False)
            else:
                button.config(state="normal")
                self._set_button_color(button, address in self.target_list)

        self._update_status()


class SportListPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.default_bg = self.cget("bg")

        title_label = tk.Label(self, text="種目一覧", font=("Helvetica", 28))
        title_label.pack(pady=(25, 10))

        # スクロール可能な種目リスト領域
        list_wrapper = tk.Frame(self)
        list_wrapper.pack(fill="both", expand=True, padx=40, pady=10)

        self.canvas = tk.Canvas(list_wrapper, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(list_wrapper, orient="vertical", command=self.canvas.yview)
        self.list_frame = tk.Frame(self.canvas)

        self.list_frame.bind(
            "<Configure>",
            lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.list_frame, anchor="nw")
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width),
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        bottom_area = tk.Frame(self)
        bottom_area.pack(pady=(10, 30))

        self.add_button = tk.Button(
            bottom_area,
            text="種目を追加",
            font=("Helvetica", 13),
            padx=15,
            pady=6,
            command=self.add_sport,
        )
        self.add_button.pack(side="left", padx=12)

        self.create_button = tk.Button(
            bottom_area,
            text="作成開始",
            font=("Helvetica", 13),
            padx=15,
            pady=6,
            state="disabled",
            command=self.make_tornament,
        )
        self.create_button.pack(side="left", padx=12)

    def add_sport(self):
        self.controller.editing_index = None
        self.controller.editing_sport = {
            "name": "",
            "class_list": [],
            "class_ex_list": [],
            "apply_first_match_rule": True,
        }
        self.controller.show_frame("Input_SportNamePage")

    def edit_sport(self, index):
        sport = self.controller.sports[index]
        self.controller.editing_index = index
        self.controller.editing_sport = {
            "name": sport["name"],
            "class_list": sport["class_list"][:],
            "class_ex_list": sport["class_ex_list"][:],
            "apply_first_match_rule": sport.get("apply_first_match_rule", True),
        }
        self.controller.show_frame("Input_SportNamePage")

    def delete_sport(self, index):
        sport_name = self.controller.sports[index]["name"]
        if messagebox.askyesno("削除確認", f"「{sport_name}」を削除しますか？", parent=self):
            del self.controller.sports[index]
            self.on_show()

    def toggle_rule(self, index):
        sport = self.controller.sports[index]
        sport["apply_first_match_rule"] = not sport.get("apply_first_match_rule", True)
        self.on_show()

    def show_class_list(self, index):
        sport = self.controller.sports[index]
        main_labels = translate_list(sorted(sport["class_list"]))
        ex_labels = translate_list(sorted(sport["class_ex_list"]))
        rule_text = "適用" if sport.get("apply_first_match_rule", True) else "適用しない"

        modal = tk.Toplevel(self)
        modal.title(f"{sport['name']} - クラスリスト")
        modal.resizable(False, False)
        modal.transient(self.winfo_toplevel())
        modal.grab_set()

        frame = tk.Frame(modal, padx=24, pady=20)
        frame.pack()

        tk.Label(frame, text=sport["name"], font=("Helvetica", 20, "bold")).pack(pady=(0, 8))
        tk.Label(
            frame,
            text=f"出場クラス数: {len(main_labels)} ｜ 初戦ルール: {rule_text}",
            font=("Helvetica", 12),
        ).pack(pady=(0, 12))

        tk.Label(
            frame,
            text=f"出場クラス:\n{', '.join(main_labels)}",
            font=("Helvetica", 12),
            wraplength=380,
            justify="left",
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(
            frame,
            text=f"優秀戦績クラス:\n{', '.join(ex_labels) if ex_labels else 'なし'}",
            font=("Helvetica", 12),
            wraplength=380,
            justify="left",
        ).pack(anchor="w", pady=(0, 16))

        tk.Button(frame, text="閉じる", width=10, command=modal.destroy).pack()

    def on_show(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        sports = self.controller.sports

        if not sports:
            empty_label = tk.Label(
                self.list_frame,
                text="登録されている種目はありません",
                font=("Helvetica", 18),
            )
            empty_label.pack(pady=60)
            self.add_button.config(state="normal")
            self.create_button.config(state="disabled")
            return

        for index, sport in enumerate(sports):
            row_frame = tk.Frame(self.list_frame, bd=1, relief="groove", padx=12, pady=8)
            row_frame.pack(fill="x", pady=4)

            rule_on = sport.get("apply_first_match_rule", True)
            info_text = f"{index + 1}. {sport['name']}  （{len(sport['class_list'])}クラス）"

            tk.Label(
                row_frame,
                text=info_text,
                font=("Helvetica", 15),
                anchor="w",
            ).pack(side="left", padx=(4, 10))

            rule_btn = tk.Button(
                row_frame,
                text="初戦ルール: ON" if rule_on else "初戦ルール: OFF",
                width=13,
                font=("Helvetica", 11),
                command=lambda idx=index: self.toggle_rule(idx),
            )
            if is_mac:
                rule_btn.config(
                    highlightbackground="#005EE0" if rule_on else self.default_bg
                )
            else:
                rule_btn.config(
                    bg="#005EE0" if rule_on else self.default_bg,
                    fg="white" if rule_on else "black",
                )
            rule_btn.pack(side="left", padx=6)

            tk.Button(
                row_frame,
                text="削除",
                width=6,
                command=lambda idx=index: self.delete_sport(idx),
            ).pack(side="right", padx=3)

            tk.Button(
                row_frame,
                text="編集",
                width=6,
                command=lambda idx=index: self.edit_sport(idx),
            ).pack(side="right", padx=3)

            tk.Button(
                row_frame,
                text="クラス確認",
                width=9,
                command=lambda idx=index: self.show_class_list(idx),
            ).pack(side="right", padx=3)

        self.add_button.config(state="normal")
        self.create_button.config(state="normal")

    def make_tornament(self):
        try:
            outcome = main_function(self.controller.sports)
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("エラー", str(error), parent=self)
            return

        self.controller.last_outcome = outcome
        self.controller.show_frame("FinalPage")


class FinalPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.excel_path = None

        center = tk.Frame(self)
        center.pack(expand=True)

        label = tk.Label(center, text="完成", font=("Helvetica", 35))
        label.pack(pady=(0, 20))

        self.path_label = tk.Label(center, text="", font=("Helvetica", 12), wraplength=600)
        self.path_label.pack(pady=(0, 15))

        self.warning_label = tk.Label(
            center,
            text="",
            font=("Helvetica", 13),
            fg="#B45309",
            wraplength=640,
            justify="left",
        )
        self.warning_label.pack(pady=(0, 8))

        self.warning_box_frame = tk.Frame(center)
        self.warning_text = tk.Text(
            self.warning_box_frame,
            width=66,
            height=7,
            font=("Helvetica", 12),
            fg="#92400E",
            bg=self.cget("bg"),
            relief="groove",
            bd=1,
            wrap="word",
            padx=8,
            pady=6,
        )
        self.warning_scroll = tk.Scrollbar(
            self.warning_box_frame, orient="vertical", command=self.warning_text.yview
        )
        self.warning_text.config(yscrollcommand=self.warning_scroll.set)
        self.warning_text.pack(side="left", fill="both", expand=True)
        self.warning_scroll.pack(side="right", fill="y")

        self.btn_area = tk.Frame(center)
        self.btn_area.pack(pady=10)

        self.open_button = tk.Button(
            self.btn_area,
            text="エクセルファイルを確認",
            font=("Helvetica", 14),
            padx=18,
            pady=8,
            command=self.open_excel,
        )
        self.open_button.pack(side="left", padx=10)

        back_button = tk.Button(
            self.btn_area,
            text="種目一覧に戻る",
            font=("Helvetica", 14),
            padx=18,
            pady=8,
            command=lambda: controller.show_frame("SportListPage"),
        )
        back_button.pack(side="left", padx=10)

    def on_show(self):
        outcome = self.controller.last_outcome or {}
        self.excel_path = outcome.get("excel_path")
        warnings = outcome.get("warnings", [])

        if self.excel_path:
            self.path_label.config(text=f"保存先: {self.excel_path}")
            self.open_button.config(state="normal")
        else:
            self.path_label.config(text="")
            self.open_button.config(state="disabled")

        if warnings:
            self.warning_label.config(
                text="※ 初戦ルールを完全に満たす組み合わせが見つからなかったため、\n   重複が最小となる最適な組み合わせで確定しました：",
                fg="#B45309",
            )
            detail_lines = []
            for w in warnings:
                details = w.get("details", [])
                if details:
                    detail_lines.append(f"■ {w['name']}（重複 {w['conflicts']}件）")
                    for d in details:
                        others = "・".join(d["other_sports"])
                        detail_lines.append(
                            f"   - {d['class']}：{others} と第{d['match_index']}試合枠で重複"
                        )
                else:
                    detail_lines.append(f"■ {w['name']}（初戦重複: {w['conflicts']}件）")

            self.warning_text.config(state="normal")
            self.warning_text.delete("1.0", tk.END)
            self.warning_text.insert("1.0", "\n".join(detail_lines))
            self.warning_text.config(state="disabled")
            self.warning_box_frame.pack(before=self.btn_area, pady=(0, 16))
        else:
            self.warning_box_frame.pack_forget()
            self.warning_label.config(
                text="すべてのルールを満たす組み合わせで確定しました。",
                fg="#047857",
            )

    def open_excel(self):
        if not self.excel_path or not os.path.exists(self.excel_path):
            messagebox.showerror("エラー", "Excelファイルが見つかりませんでした。", parent=self)
            return
        try:
            open_file_with_os(self.excel_path)
        except Exception as error:
            messagebox.showerror("エラー", f"Excelファイルを開けませんでした:\n{error}", parent=self)


class class_main(Input_class_listPage):
    def __init__(self, parent, controller):
        super().__init__(
            parent,
            controller,
            title="出場クラス",
            name="first_list       :",
            target_list=controller.editing_sport["class_list"],
            max_select=25,
            bg="#E00000",
            next_page="ex_class",
            prev_page="Input_SportNamePage",
            first_state="disabled",
            restrict_to_main=False,
        )


class ex_class(Input_class_listPage):
    def __init__(self, parent, controller):
        def register_sport():
            sport = controller.editing_sport

            if not sport["name"]:
                return
            if len(sport["class_list"]) < 8:
                return

            saved = {
                "name": sport["name"],
                "class_list": sport["class_list"][:],
                "class_ex_list": sport["class_ex_list"][:],
                "apply_first_match_rule": sport.get("apply_first_match_rule", True),
            }

            if controller.editing_index is not None:
                controller.sports[controller.editing_index] = saved
            else:
                controller.sports.append(saved)

            controller.editing_index = None

        super().__init__(
            parent,
            controller,
            title="優秀戦績クラス",
            name="first_ex_list    :",
            target_list=controller.editing_sport["class_ex_list"],
            max_select=3,
            bg="#005EE0",
            next_page="SportListPage",
            prev_page="class_main",
            first_state="normal",
            complete_command=register_sport,
            restrict_to_main=True,
        )


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tkinter change page")
        self.geometry("800x600")

        self.sports = []
        self.editing_index = None
        self.last_outcome = None

        self.editing_sport = {
            "name": "",
            "class_list": [],
            "class_ex_list": [],
            "apply_first_match_rule": True,
        }

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        for F in (
            MainPage,
            SportListPage,
            Input_SportNamePage,
            class_main,
            ex_class,
            FinalPage,
        ):
            page_name = F.__name__
            frame = F(container, self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("MainPage")

    def show_frame(self, page_name):
        frame = self.frames[page_name]

        if page_name == "class_main":
            frame.set_target_list(self.editing_sport["class_list"])

        elif page_name == "ex_class":
            frame.set_target_list(self.editing_sport["class_ex_list"])

        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()


if __name__ == "__main__":
    app = App()
    app.mainloop()
