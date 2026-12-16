import tkinter as tk
import platform     #OS判別

from control    import translate_list
from main       import main_function

is_mac = platform.system() == "Darwin"      #OS判別

class MainPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        label = tk.Label(self, text="Main Page", font=("Helvetica", 35))
        label.pack(expand=True)

        button = tk.Button(self, text="作成開始",command=lambda: controller.show_frame("SportListPage"))
        button.pack()



class Input_SportNamePage(tk.Frame):
    def __init__(self, parent, controller):
            super().__init__(parent)

            label   = tk.Label(self, text="種目名入力", font=("Helvetica", 35))
            label.pack(pady=30)

            entry = tk.Entry(self, font=("Helvetica", 20))
            entry.pack(pady=10)

            def save_sport_name():
                sport_name = entry.get().strip()
                if not sport_name:
                    return

                registered_names    = [sport["name"] for sport in controller.sports]

                if sport_name in registered_names:
                    return

                controller.editing_sport    = {
                    "name":             sport_name,
                    "class_list":       [],
                    "class_ex_list":    [],
                    "use_first_rule":   True
                }

                entry.delete(0, tk.END)

                controller.show_frame("class_main")

            button  = tk.Button(self, text="決定", command=save_sport_name)
            button.pack()
            

class Input_class_listPage(tk.Frame):
    def __init__(self, parent, controller, title, name, target_list, max_select, bg, next_page, first_state, complete_command=None):
        super().__init__(parent)
        self.controller         = controller
        self.target_list        = target_list
        self.max_select         = max_select
        self.bg                 = bg
        self.next_page          = next_page
        self.first_state        = first_state
        self.default_bg         = self.cget("bg")
        self.complete_command   = complete_command
        self.class_buttons       = {}
        self.all_selected       = False


        def toggle_class(r, c, b):

            address = (r+1)*10 + (c+1)

            if address in self.target_list:
                self.target_list.remove(address)
                if is_mac:
                    b.config(highlightbackground=self.default_bg)     #MacOS
                else:
                    b.config(bg=self.default_bg)                      #WindowsOS
            else:
                if len(self.target_list) < self.max_select:
                    self.target_list.append(address)
                    if is_mac:
                        b.config(highlightbackground=self.bg)
                    else:
                        b.config(bg=self.bg)
            print(name, self.target_list)

            if self.max_select != 3:
                self.all_selected = len(self.target_list) == 25
                if self.all_selected:
                    self.toggle_button.config(text="全解除")
                else:
                    self.toggle_button.config(text="全選択")

                if len(self.target_list) >= 8:     #8クラス未満
                    self.next_button.config(state="normal")   
                else:
                    self.next_button.config(state="disabled") 

        def toggle_all():

            if not self.all_selected:
                self.target_list.clear()

                for row in range(5):
                    for column in range(5):
                        address = (row+1)*10 + (column+1)
                        self .target_list.append(address)
                        button = self.class_buttons[(row, column)]
                        if is_mac:
                            button.config(highlightbackground=self.bg)
                        else:
                            button.config(bg=self.bg)

                self.toggle_button.config(text="全解除")
                self.next_button.config(state ="normal")
                self.all_selected = True

            else:
                self.target_list.clear()

                for button in self.class_buttons.values():
                    if is_mac:
                        button.config(highlightbackground=self.default_bg)
                    else:
                        button.config(bg=self.default_bg)

                self.toggle_button.config(text="全選択")
                if self.max_select != 3:
                    self.next_button.config(state="disabled")

                self.all_selected = False
                
            print(name, self.target_list)

        #__________
        top_area    = tk.Frame(self)
        top_area.pack(fill="x")

        label       = tk.Label(self, text=title, font=("Helvetica", 35))
        label.pack(pady=20)
        #__________
        grid_area   =tk.Frame(self)
        grid_area.pack(expand=True)

        class_type  = ["A", "E", "S", "C", "M"]

        for row in range(5):
            for column, letter in enumerate(class_type):        #enumerate:https://note.nkmk.me/python-enumerate-start/
                text    = f"{row+1}{letter}"
    
                class_button  = tk.Button(grid_area, text=text)
                self.class_buttons[(row, column)] = class_button
                class_button.config(command= lambda r=row, c=column, b=class_button:toggle_class(r, c, b))
                class_button.grid(row=row, column=column)
        #__________
        bottom_area =tk.Frame(self)
        bottom_area.pack()

        if self.max_select != 3:
            self.all_selected = False
            self.toggle_button = tk.Button(bottom_area, text="全選択", command=toggle_all)
            self.toggle_button.pack(side="left", padx=5)


        def move_next():
            if self.complete_command is not None:
                self.complete_command()
        
            controller.show_frame(self.next_page)

        self.next_button = tk.Button(bottom_area, text="完了", command=move_next, state=first_state)
        self.next_button.pack(side="left", padx=5)
        #__________

    def set_target_list(self,target_list):
                self.target_list    = target_list

    def on_show(self):
        for button in self.class_buttons.values():
            if is_mac:
                button.config(highlightbackground=self.default_bg)
            else:
                button.config(bg=self.default_bg)
        self.all_selected   = False
        if self.max_select != 3:
            self.toggle_button.config(text="全選択")
        self.next_button.config(state=self.first_state)

class SportListPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)

        self.controller = controller

        #__________    
        self.list_area  = tk.Frame(self)
        self.list_area.pack(pady=30)

        self.add_button  = tk.Button(self, text="種目を追加", command=self.add_sport)
        self.add_button.pack(pady=10)

        self.create_button = tk.Button(self, text="作成開始", state="disabled", command=self.make_tornament)
        self.create_button.pack(pady=10)
        #__________
        
    def add_sport(self):
        self.controller.editing_sport   = {
            "name":             "",
            "class_list":       [],
            "class_ex_list":    [],
            "use_first_rule":   True
        }
        self.controller.show_frame("Input_SportNamePage")

    def toggle_first_rule(self, index):
        current     = self.controller.sports[index]["use_first_rule"]
        self.controller.sports[index]["use_first_rule"] = not current
        self.on_show()
    
    def on_show(self):
        for widget in self.list_area.winfo_children():
            widget.destroy()
        sports  = self.controller.sports

        if sports:
            for index, sport in enumerate(sports):
                row_frame   = tk.Frame(self.list_area)
                row_frame.pack(fill="x", pady=5)

                name_label  = tk.Label(row_frame, text=f"{index+1}.{sport['name']}", font=("Helvetica", 20), width=15, anchor="w")
                name_label.pack(side="left", padx=10)

                use_rule    = sport.get("use_first_rule", True)
                btn_text    = "初戦ルール:ON" if use_rule else "初戦ルール:OFF"
                btn_color   = "#2E7D32" if use_rule else "#757575"

                rule_button = tk.Button(row_frame, text=btn_text, font=("Helvetica", 14), command=lambda i=index: self.toggle_first_rule(i))
                
                if is_mac:
                    rule_button.config(highlightbackground=btn_color)
                else:
                    rule_button.config(bg=btn_color, fg="white")
                rule_button.pack(side="left", padx=10)
            
            self.add_button.config(state="normal")
            self.create_button.config(state="normal")
        else:
            empty_label = tk.Label(self.list_area, text="登録されている種目はありません", font=("Helvetica", 20))
            empty_label.pack()

            self.add_button.config(state="normal")
            self.create_button.config(state="disabled")
    
    def make_tornament(self):
        try:
            main_function(self.controller.sports)
        except (ValueError, RuntimeError) as error:
            print(error)
            return
        
        self.controller.show_frame("FinalPage")

class FinalPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        label = tk.Label(self, text="完成", font=("Helvetica", 35))
        label.pack(expand=True)



class class_main(Input_class_listPage):
    def __init__(self, parent, controller):
        super().__init__(parent,controller,
                        title       = "出場クラス",
                        name        = "first_list       :",
                        target_list = controller.editing_sport["class_list"],
                        max_select  = 25,
                        bg          = "#E00000",
                        next_page   = "ex_class",
                        first_state = "disabled"
                        )

class ex_class(Input_class_listPage):
    def __init__(self, parent, controller):
        def register_sport():
            sport   = controller.editing_sport

            if not sport["name"]:
                return
            if len(sport["class_list"]) < 8:
                return
            controller.sports.append({
                "name":             sport["name"],
                "class_list":       sport["class_list"][:],
                "class_ex_list":    sport["class_ex_list"][:],
                "use_first_rule":   sport.get("use_first_rule", True)
            })
        super().__init__(parent,controller,
                        title               = "優秀戦績クラス",
                        name                = "first_ex_list    :",
                        target_list         = controller.editing_sport["class_ex_list"],
                        max_select          = 3,
                        bg                  = "#005EE0",
                        next_page           = "SportListPage",
                        first_state         = "normal",
                        complete_command    = register_sport
                        )


class App(tk.Tk):
    def __init__(self):

        super().__init__()
        self.title("Tkinter change page")
        self.geometry("800x600")

        self.sports         = []

        self.editing_sport  = {
            "name":             "",
            "class_list":       [],
            "class_ex_list":    []
        }

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)

        self.frames = {}
        
        for F in (
                MainPage, 
                SportListPage,
                Input_SportNamePage,
                class_main, ex_class, 
                FinalPage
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