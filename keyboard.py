# Virtual Keyboard using tkinter
# Features:
# - On-screen keyboard with letters, numbers & symbols toggle
# - Emoji panel
# - Dark / Light theme toggle
# - Click sound using root.bell()
# - "Vibration" simulated by window shake on key press (desktop only)
# - Simple autocomplete suggestions for the current word
# - Works in a desktop Python environment with tkinter (no external libs required)
# Save this as virtual_keyboard.py and run: python virtual_keyboard.py

import tkinter as tk
from tkinter import ttk
import sys

# small autocomplete dictionary
WORDLIST = [
    "hello", "hey", "hi", "how", "howdy", "thanks", "thank", "please", "python", "keyboard",
    "virtual", "example", "yes", "no", "good", "great", "awesome", "see", "soon", "today",
    "tomorrow", "night", "morning", "evening", "computer", "mobile", "touch", "click"
]

class VirtualKeyboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Virtual Keyboard - Python (tkinter)")
        self.geometry("900x480")
        self.minsize(600, 400)
        self.theme = "light"  # or "dark"
        self.vibration = True
        self.number_mode = False
        self.create_widgets()
        self.apply_theme()

    def create_widgets(self):
        # top frame: text entry and controls
        top = ttk.Frame(self)
        top.pack(side="top", fill="x", padx=6, pady=6)

        self.text = tk.Text(top, height=6, wrap="word", font=("Segoe UI", 14))
        self.text.pack(side="left", fill="both", expand=True, padx=(0,6))
        self.text.bind("<KeyRelease>", self.on_text_change)

        controls = ttk.Frame(top, width=200)
        controls.pack(side="right", fill="y")

        self.autocomplete_frame = ttk.Frame(controls)
        self.autocomplete_frame.pack(fill="x", pady=(0,6))

        # suggestions will be placed here
        self.suggestions = []

        btn_row = ttk.Frame(controls)
        btn_row.pack(fill="x", pady=4)
        self.theme_btn = ttk.Button(btn_row, text="Dark Theme", command=self.toggle_theme)
        self.theme_btn.pack(fill="x", pady=2)
        self.num_btn = ttk.Button(btn_row, text="123", command=self.toggle_numbers)
        self.num_btn.pack(fill="x", pady=2)
        self.emoji_btn = ttk.Button(btn_row, text="😊", command=self.toggle_emoji_panel)
        self.emoji_btn.pack(fill="x", pady=2)
        self.vib_btn = ttk.Button(btn_row, text="Vibration: ON", command=self.toggle_vibration)
        self.vib_btn.pack(fill="x", pady=2)
        self.clear_btn = ttk.Button(btn_row, text="Clear Text", command=lambda: self.text.delete("1.0", "end"))
        self.clear_btn.pack(fill="x", pady=6)

        # emoji panel (hidden by default)
        self.emoji_panel = ttk.Frame(self)
        self.emoji_panel.pack(side="bottom", fill="x")
        self.emoji_panel_visible = False
        emojis = [
            "😀","😁","😂","🤣","😊","😍","😘","😜","👍","🙏","🔥","✨","🎉","❤️","😎",
            "😢","😡","🤔","🤗","🤩","🤖","🍕","☕","🍩","🌟","💡","📱","🎵","📷","🌈"
        ]
        row = 0; col = 0
        for e in emojis:
            b = ttk.Button(self.emoji_panel, text=e, width=3,
                           command=lambda ch=e: self.insert_text(ch))
            b.grid(row=row, column=col, padx=2, pady=2)
            col += 1
            if col >= 15:
                col = 0; row += 1
        self.emoji_panel.forget()

        # keyboard frame
        self.kb_frame = ttk.Frame(self)
        self.kb_frame.pack(side="bottom", fill="x", padx=6, pady=6)

        self.create_keyboard_keys()

    def create_keyboard_keys(self):
        # clear frame
        for child in self.kb_frame.winfo_children():
            child.destroy()

        rows_letters = [
            list("qwertyuiop"),
            list("asdfghjkl"),
            list("zxcvbnm")
        ]
        rows_numbers = [
            list("1234567890"),
            list("-/:;()$&@\""),
            list(".,?!'[]{}#%^*")
        ]

        layout = rows_numbers if self.number_mode else rows_letters

        for r, row in enumerate(layout):
            row_frame = ttk.Frame(self.kb_frame)
            row_frame.pack(side="top", pady=3)
            for key in row:
                b = ttk.Button(row_frame, text=key, width=5, command=lambda ch=key: self.on_key_press(ch))
                b.pack(side="left", padx=2)

            if not self.number_mode and r == 1:
                # add enter and backspace on second letter row
                enter = ttk.Button(row_frame, text="Enter", width=6, command=self.enter_key)
                enter.pack(side="left", padx=8)
                back = ttk.Button(row_frame, text="⌫", width=6, command=self.backspace)
                back.pack(side="left", padx=2)

        # bottom row with space, emoji, mode toggles
        bottom = ttk.Frame(self.kb_frame)
        bottom.pack(side="top", pady=6, fill="x")
        space = ttk.Button(bottom, text="Space", command=lambda: self.on_key_press(" "))
        space.pack(side="left", expand=True, fill="x", padx=6)
        comma = ttk.Button(bottom, text=",", width=6, command=lambda: self.on_key_press(","))
        comma.pack(side="left", padx=4)
        period = ttk.Button(bottom, text=".", width=6, command=lambda: self.on_key_press("."))
        period.pack(side="left", padx=4)
        caps = ttk.Button(bottom, text="Caps", width=6, command=self.toggle_caps)
        caps.pack(side="left", padx=4)

        # track caps state
        self.caps = False

    def on_key_press(self, ch):
        # play click sound
        try:
            self.bell()
        except Exception:
            pass
        # simulate vibration by quick window shake if enabled
        if self.vibration:
            self.shake_window()

        # handle caps
        if self.caps and len(ch) == 1 and ch.isalpha():
            ch = ch.upper()

        self.insert_text(ch)
        self.update_suggestions()

    def insert_text(self, text_to_insert):
        self.text.insert("insert", text_to_insert)
        self.text.focus_set()
        self.on_text_change(None)

    def enter_key(self):
        self.insert_text("\n")

    def backspace(self):
        # delete previous character
        try:
            self.text.delete("insert-1c")
        except Exception:
            pass
        self.on_text_change(None)

    def toggle_theme(self):
        self.theme = "dark" if self.theme == "light" else "light"
        self.apply_theme()
        self.theme_btn.configure(text="Dark Theme" if self.theme == "light" else "Light Theme")

    def apply_theme(self):
        if self.theme == "light":
            bg="#f5f5f5"; fg="#111111"; key_bg="#ffffff"
        else:
            bg="#2b2b2b"; fg="#eaeaea"; key_bg="#3a3a3a"

        style = ttk.Style()
        style.theme_use('default')
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TButton", background=key_bg, foreground=fg, relief="raised")

        self.configure(background=bg)
        self.text.configure(background="#ffffff" if self.theme=="light" else "#1e1e1e",
                            foreground="#000000" if self.theme=="light" else "#ffffff",
                            insertbackground=fg)
        # update other widgets' bg if necessary
        for child in self.winfo_children():
            try:
                child.configure(background=bg)
            except Exception:
                pass

    def toggle_emoji_panel(self):
        if self.emoji_panel_visible:
            self.emoji_panel.forget()
        else:
            self.emoji_panel.pack(side="bottom", fill="x")
        self.emoji_panel_visible = not self.emoji_panel_visible

    def toggle_vibration(self):
        self.vibration = not self.vibration
        self.vib_btn.configure(text=f"Vibration: {'ON' if self.vibration else 'OFF'}")

    def toggle_numbers(self):
        self.number_mode = not self.number_mode
        self.num_btn.configure(text="ABC" if self.number_mode else "123")
        self.create_keyboard_keys()

    def toggle_caps(self):
        self.caps = not self.caps
        self.create_keyboard_keys()

    def shake_window(self):
        # small window shake effect (desktop only) to simulate vibration
        try:
            x = self.winfo_x(); y = self.winfo_y()
            for dx, dy in [(4,0),(-4,0),(2,0),(-2,0),(0,0)]:
                self.geometry(f"+{x+dx}+{y+dy}")
                self.update()
        except Exception:
            pass

    def on_text_change(self, event):
        self.update_suggestions()

    def get_current_word(self):
        # get the word characters before the insert cursor
        idx = self.text.index("insert")
        # idx format "line.column"
        line, col = map(int, idx.split("."))
        start = f"{line}.0"
        text_line = self.text.get(start, idx)
        # find last whitespace
        parts = text_line.split()
        if not parts:
            return ""
        return parts[-1]

    def update_suggestions(self):
        # remove old suggestion buttons
        for w in self.suggestions:
            w.destroy()
        self.suggestions.clear()

        cur = self.get_current_word().lower()
        if not cur:
            return

        matches = [w for w in WORDLIST if w.startswith(cur)][:5]
        for m in matches:
            b = ttk.Button(self.autocomplete_frame, text=m, width=12, command=lambda w=m: self.apply_suggestion(w))
            b.pack(side="left", padx=3, pady=2)
            self.suggestions.append(b)

    def apply_suggestion(self, suggestion):
        # replace current word with suggestion
        idx = self.text.index("insert")
        line, col = map(int, idx.split("."))
        start = f"{line}.0"
        text_line = self.text.get(start, idx)
        parts = text_line.split()
        if not parts:
            # just insert
            self.insert_text(suggestion + " ")
            return
        last_word = parts[-1]
        # delete last_word characters before insert
        for _ in range(len(last_word)):
            try:
                self.text.delete("insert-1c")
            except Exception:
                pass
        self.insert_text(suggestion + " ")
        self.update_suggestions()


if __name__ == "__main__":
    app = VirtualKeyboard()
    app.mainloop()



