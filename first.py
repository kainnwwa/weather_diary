import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

DATA_FILE = "weather_data.json"
entries = []

def load_data():
    global entries
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            entries = json.load(f)
    refresh_display()

def save_data():
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=4, ensure_ascii=False)

def add_entry():
    date = date_entry.get().strip()
    temp = temp_entry.get().strip()
    desc = desc_entry.get().strip()
    precip = precip_var.get()
    
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except:
        messagebox.showerror("Ошибка", "Неверный формат даты!\nИспользуйте ГГГГ-ММ-ДД")
        return
    
    try:
        temp_float = float(temp)
    except:
        messagebox.showerror("Ошибка", "Температура должна быть числом!")
        return
    
    if not desc:
        messagebox.showerror("Ошибка", "Введите описание погоды!")
        return
    
   
    entries.append({
        "date": date,
        "temperature": temp_float,
        "description": desc,
        "precipitation": precip
    })
    
    
    temp_entry.delete(0, tk.END)
    desc_entry.delete(0, tk.END)
    date_entry.delete(0, tk.END)
    date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
    
    refresh_display()
    messagebox.showinfo("Успех", "Запись добавлена!")


def refresh_display(data=None):
    tree.delete(*tree.get_children())
    display_data = data if data is not None else entries
    for entry in display_data:
        tree.insert("", tk.END, values=(
            entry["date"],
            entry["temperature"],
            entry["description"],
            entry["precipitation"]
        ))

def apply_filter():
    filter_date = filter_date_entry.get().strip()
    filter_temp = filter_temp_entry.get().strip()
    
    filtered = entries.copy()
    
  
    if filter_date:
        filtered = [e for e in filtered if e["date"] == filter_date]
    
  
    if filter_temp:
        try:
            temp_min = float(filter_temp)
            filtered = [e for e in filtered if e["temperature"] > temp_min]
        except:
            messagebox.showerror("Ошибка", "Температура фильтра должна быть числом!")
            return
    
    refresh_display(filtered)


def reset_filter():
    filter_date_entry.delete(0, tk.END)
    filter_temp_entry.delete(0, tk.END)
    refresh_display()

def delete_entry():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Внимание", "Выберите запись для удаления!")
        return
    
    if messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
        for item in selected:
            values = tree.item(item)["values"]
            for i, entry in enumerate(entries):
                if (entry["date"] == values[0] and 
                    entry["temperature"] == values[1] and
                    entry["description"] == values[2]):
                    del entries[i]
                    break
        refresh_display()

root = tk.Tk()
root.title("Дневник погоды")
root.geometry("850x500")

input_frame = tk.LabelFrame(root, text="Новая запись", padx=10, pady=5)
input_frame.pack(fill=tk.X, padx=10, pady=5)

tk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5)
date_entry = tk.Entry(input_frame, width=15)
date_entry.grid(row=0, column=1, padx=5)
date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

tk.Label(input_frame, text="Температура:").grid(row=0, column=2, padx=5)
temp_entry = tk.Entry(input_frame, width=10)
temp_entry.grid(row=0, column=3, padx=5)

tk.Label(input_frame, text="Описание:").grid(row=1, column=0, padx=5)
desc_entry = tk.Entry(input_frame, width=40)
desc_entry.grid(row=1, column=1, columnspan=2, padx=5)

tk.Label(input_frame, text="Осадки:").grid(row=1, column=3, padx=5)
precip_var = tk.StringVar(value="нет")
tk.Radiobutton(input_frame, text="Да", variable=precip_var, value="да").grid(row=1, column=4)
tk.Radiobutton(input_frame, text="Нет", variable=precip_var, value="нет").grid(row=1, column=5)

tk.Button(input_frame, text="Добавить запись", command=add_entry, bg="lightgreen").grid(row=2, column=0, columnspan=6, pady=10)

filter_frame = tk.LabelFrame(root, text="Фильтр", padx=10, pady=5)
filter_frame.pack(fill=tk.X, padx=10, pady=5)

tk.Label(filter_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5)
filter_date_entry = tk.Entry(filter_frame, width=15)
filter_date_entry.grid(row=0, column=1, padx=5)

tk.Label(filter_frame, text="Температура выше:").grid(row=0, column=2, padx=5)
filter_temp_entry = tk.Entry(filter_frame, width=10)
filter_temp_entry.grid(row=0, column=3, padx=5)

tk.Button(filter_frame, text="Фильтровать", command=apply_filter).grid(row=0, column=4, padx=5)
tk.Button(filter_frame, text="Сбросить", command=reset_filter).grid(row=0, column=5)

tree_frame = tk.Frame(root)
tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

scrollbar = tk.Scrollbar(tree_frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

tree = ttk.Treeview(tree_frame, columns=("date", "temp", "desc", "precip"), 
                     show="headings", yscrollcommand=scrollbar.set)
scrollbar.config(command=tree.yview)
tree.pack(fill=tk.BOTH, expand=True)

tree.heading("date", text="Дата")
tree.heading("temp", text="Температура")
tree.heading("desc", text="Описание")
tree.heading("precip", text="Осадки")

tree.column("date", width=100)
tree.column("temp", width=80)
tree.column("desc", width=400)
tree.column("precip", width=60)

tk.Button(root, text="Удалить выбранную запись", command=delete_entry, bg="lightcoral").pack(pady=5)

load_data()

def on_closing():
    save_data()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()