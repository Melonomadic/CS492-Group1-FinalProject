import tkinter as tk
from tkinter import ttk


root = tk.Tk()
root.title("Find a Flight")

fields = [
    ("Flight number", "flight_number"),
    ("Departing airport", "departing_airport"),
    ("Destination airport", "destination_airport"),
    ("Date of flight", "flight_date"),
]
entries = {}

for row, (label, name) in enumerate(fields):
    ttk.Label(root, text=label).grid(row=row, column=0, padx=8, pady=6, sticky="w")
    entry = ttk.Entry(root, width=30)
    entry.grid(row=row, column=1, padx=8, pady=6)
    entries[name] = entry

ttk.Button(root, text="Search flights").grid(
    row=len(fields), column=0, columnspan=2, pady=10
)

root.mainloop()
