#!/usr/bin/env python3
import tkinter as tk

score = 0
root = tk.Tk()
root.title("Button Clicker")
root.configure(bg="#10131c")
root.attributes("-fullscreen", True)

score_label = tk.Label(
    root, text="0", font=("DejaVu Sans", 42, "bold"),
    fg="#ffffff", bg="#10131c"
)
score_label.pack(pady=(55, 20))

def clicked():
    global score
    score += 1
    score_label.config(text=str(score))

button = tk.Button(
    root, text="CLICK", command=clicked,
    font=("DejaVu Sans", 34, "bold"),
    fg="#ffffff", bg="#5865f2", activebackground="#7180ff",
    activeforeground="#ffffff", relief="flat", bd=0,
    padx=90, pady=42, cursor="hand2"
)
button.pack(expand=True)

# Escape is the only exit shortcut; there are no dialogs or prompts.
root.bind("<Escape>", lambda _event: root.destroy())
root.mainloop()
