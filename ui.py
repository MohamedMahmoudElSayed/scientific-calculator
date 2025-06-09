# === ui.py ===
# GUI definition and event logic with themes, font scaling, and programmable memory slots

import tkinter as tk
from tkinter import messagebox
from evaluator import safe_eval
from logic import validate_expression, add_to_history, get_history

class CalculatorApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Scientific Calculator")
        self.root.geometry("500x650")

        self.theme = "light"
        self.font_size = 14

        self.entry_var = tk.StringVar()
        self.memory_slots = {f"M{i}": None for i in range(1, 4)}  # M1, M2, M3

        self.setup_ui()
        self.apply_theme()

    def setup_ui(self):
        self.menu = tk.Menu(self.root)
        self.root.config(menu=self.menu)

        theme_menu = tk.Menu(self.menu, tearoff=0)
        theme_menu.add_command(label="Light Theme", command=lambda: self.set_theme("light"))
        theme_menu.add_command(label="Dark Theme", command=lambda: self.set_theme("dark"))
        self.menu.add_cascade(label="Theme", menu=theme_menu)

        font_menu = tk.Menu(self.menu, tearoff=0)
        font_menu.add_command(label="Increase Font", command=lambda: self.adjust_font(2))
        font_menu.add_command(label="Decrease Font", command=lambda: self.adjust_font(-2))
        self.menu.add_cascade(label="Font Size", menu=font_menu)

        self.entry = tk.Entry(self.root, textvariable=self.entry_var, font=("Arial", self.font_size))
        self.entry.pack(fill="x", padx=10, pady=10)
        self.entry.focus_set()

        self.result = tk.Label(self.root, text="", font=("Arial", self.font_size))
        self.result.pack(fill="x", padx=10, pady=10)

        self.memory_label = tk.Label(self.root, text="Memory: M1=None, M2=None, M3=None", font=("Arial", 10), fg="gray")
        self.memory_label.pack(pady=3)

        self.buttons_frame = tk.Frame(self.root)
        self.buttons_frame.pack()

        self.create_buttons()

        self.history_box = tk.Listbox(self.root, height=5)
        self.history_box.pack(fill="x", padx=10, pady=5)
        self.history_box.bind("<Double-Button-1>", self.insert_from_history)

        self.tooltip_label = tk.Label(self.root, text="", font=("Arial", 10), fg="gray")
        self.tooltip_label.pack(pady=3)

        self.root.bind('<Return>', lambda e: self.evaluate_expression())
        self.root.bind('<Escape>', lambda e: self.clear_entry())
        self.root.bind('<Control-c>', lambda e: self.copy_result())

    def set_theme(self, theme):
        self.theme = theme
        self.apply_theme()

    def apply_theme(self):
        bg = "#ffffff" if self.theme == "light" else "#2e2e2e"
        fg = "#000000" if self.theme == "light" else "#ffffff"
        entry_bg = "#ffffff" if self.theme == "light" else "#3c3c3c"
        self.root.configure(bg=bg)
        self.entry.configure(bg=entry_bg, fg=fg, insertbackground=fg)
        self.result.configure(bg=bg, fg=fg)
        self.memory_label.configure(bg=bg, fg="gray")
        self.tooltip_label.configure(bg=bg, fg="gray")
        self.history_box.configure(bg=entry_bg, fg=fg)

    def adjust_font(self, delta):
        self.font_size += delta
        self.entry.configure(font=("Arial", self.font_size))
        self.result.configure(font=("Arial", self.font_size))

    def create_buttons(self):
        self.tooltips = {
            "sqrt": "Square root", "log": "Natural log (base e)", "exp": "Exponential e^x",
            "**": "Power", "sin": "Sine (degrees)", "cos": "Cosine (degrees)", "tan": "Tangent (degrees)",
            "pi": "Pi constant", "e": "Euler's number", "tau": "Tau (2π)",
            "M1S": "Store in M1", "M1R": "Recall M1",
            "M2S": "Store in M2", "M2R": "Recall M2",
            "M3S": "Store in M3", "M3R": "Recall M3"
        }

        buttons = [
            ["7", "8", "9", "/"],
            ["4", "5", "6", "*"],
            ["1", "2", "3", "-"],
            ["0", ".", "=", "+"],
            ["sqrt", "log", "exp", "**"],
            ["sin", "cos", "tan", "pi"],
            ["sinh", "cosh", "tanh", "e"],
            ["log10", "log1p", "expm1", "tau"],
            ["gamma", "lgamma", "radians", "degrees"],
            ["M1S", "M1R", "M2S", "M2R"],
            ["M3S", "M3R", "C", "CE"]
        ]

        for r, row in enumerate(buttons):
            for c, char in enumerate(row):
                b = tk.Button(self.buttons_frame, text=char, width=7, height=2,
                              command=lambda ch=char: self.on_button_click(ch))
                b.grid(row=r, column=c, padx=3, pady=3)
                tooltip = self.tooltips.get(char, None)
                if tooltip:
                    b.bind("<Enter>", lambda e, tip=tooltip: self.show_tooltip(tip))
                    b.bind("<Leave>", lambda e: self.clear_tooltip())

    def show_tooltip(self, text):
        self.tooltip_label.config(text=text)

    def clear_tooltip(self):
        self.tooltip_label.config(text="")

    def on_button_click(self, char):
        if char == "=":
            self.evaluate_expression()
        elif char == "C":
            self.clear_entry()
        elif char == "CE":
            self.entry_var.set("")
        elif char.endswith("S") and char.startswith("M"):
            try:
                slot = char[:-1]
                self.memory_slots[slot] = float(self.result.cget("text"))
                self.update_memory_label()
            except Exception:
                self.result.config(text="Error: No value to store")
        elif char.endswith("R") and char.startswith("M"):
            slot = char[:-1]
            val = self.memory_slots.get(slot)
            if val is not None:
                self.entry_var.set(self.entry_var.get() + str(val))
        elif char in {"pi", "e", "tau"}:
            self.entry_var.set(self.entry_var.get() + char)
        else:
            self.entry_var.set(self.entry_var.get() + str(char))

    def update_memory_label(self):
        status = ", ".join([f"{k}={v if v is not None else 'None'}" for k, v in self.memory_slots.items()])
        self.memory_label.config(text=f"Memory: {status}")

    def evaluate_expression(self):
        expr = self.entry_var.get()
        if not validate_expression(expr):
            self.result.config(text="Invalid input", fg="red")
            return

        result = safe_eval(expr)
        self.result.config(text=str(result), fg="black" if not str(result).startswith("Error") else "red")

        if not str(result).startswith("Error"):
            add_to_history(expr)
            self.update_history()

    def update_history(self):
        self.history_box.delete(0, tk.END)
        for item in get_history():
            self.history_box.insert(tk.END, item)

    def insert_from_history(self, event):
        selection = self.history_box.curselection()
        if selection:
            self.entry_var.set(self.history_box.get(selection[0]))

    def clear_entry(self):
        self.entry_var.set("")
        self.result.config(text="")

    def copy_result(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.result.cget("text"))

    def run(self):
        self.root.mainloop()
