from pathlib import Path
import tkinter as tk
from runner import run
from gui import Desk

if __name__ == "__main__":
    db = run(Path(__file__))
    if db:
        root = tk.Tk()
        Desk(root, db)
        root.mainloop()
