import os
import threading
import pandas as pd
import numpy as np
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk, simpledialog
import matplotlib.pyplot as plt


class PandasAutomation:

    def __init__(self, files, options, output_dir, log_box, progress_bar, status_label):
        self.files = files
        self.options = options
        self.output_dir = output_dir
        self.dataframes = []
        self.final_df = None
        self.log_box = log_box
        self.progress_bar = progress_bar
        self.status_label = status_label

        os.makedirs(self.output_dir, exist_ok=True)

    def log(self, msg):
        self.log_box.insert(tk.END, msg + "\n")
        self.log_box.see(tk.END)

    def update_progress(self, step, value):
        self.progress_bar["value"] = value
        self.status_label.config(text=f"{step}... {int(value)}%")

    def load_files(self):
        self.log("Loading CSV files...")
        for f in self.files:
            df = pd.read_csv(f)
            self.dataframes.append(df)
            self.log(f"Loaded: {os.path.basename(f)} | Shape: {df.shape}")
        self.update_progress("Files loaded", 15)

    def handle_missing(self):
        self.log("Handling missing values...")
        for i in range(len(self.dataframes)):
            df = self.dataframes[i]
            for col in df.select_dtypes(include=np.number).columns:
                df[col] = df[col].fillna(df[col].median())
            for col in df.select_dtypes(include='object').columns:
                df[col] = df[col].fillna(df[col].mode()[0])
            self.dataframes[i] = df
        self.update_progress("Missing values handled", 35)

    def remove_duplicates(self):
        self.log("Removing duplicate rows...")
        for i in range(len(self.dataframes)):
            self.dataframes[i] = self.dataframes[i].drop_duplicates()
        self.update_progress("Duplicates removed", 50)

    def clean_strings(self):
        self.log("Cleaning string columns...")
        for i in range(len(self.dataframes)):
            df = self.dataframes[i]
            for col in df.select_dtypes(include='object').columns:
                df[col] = df[col].str.lower().str.strip()
            self.dataframes[i] = df
        self.update_progress("Strings cleaned", 65)

    def merge_files(self):
        self.log("Merging all CSV files...")
        self.final_df = pd.concat(self.dataframes, ignore_index=True)
        self.update_progress("Files merged", 75)

    def generate_plot(self):
        self.log("Generating missing values plot...")
        plt.figure(figsize=(6, 4))
        self.final_df.isnull().sum().plot(kind='bar')
        plt.title("Missing Values Per Column")
        plt.tight_layout()

        plot_path = os.path.join(self.output_dir, "missing_values.png")
        plt.savefig(plot_path)
        plt.show()
        plt.close()

        self.log(f"Graph saved at: {plot_path}")
        self.update_progress("EDA plot generated", 90)

    def export_data(self):
        file_path = os.path.join(self.output_dir, "cleaned_data.csv")
        self.final_df.to_csv(file_path, index=False)
        self.log(f"Cleaned data saved at: {file_path}")
        self.update_progress("Export completed", 100)

    def run_pipeline(self):
        self.update_progress("Starting", 0)
        self.load_files()

        if self.options["missing"]:
            self.handle_missing()

        if self.options["duplicates"]:
            self.remove_duplicates()

        if self.options["cleaning"]:
            self.clean_strings()

        if self.options["merge"]:
            self.merge_files()

        if self.options["plot"]:
            self.generate_plot()

        if self.options["export"]:
            self.export_data()

        self.status_label.config(text="Automation Completed Successfully!")


# ---------------- GUI PART ---------------- #

def browse_files():
    files = filedialog.askopenfilenames(filetypes=[("CSV Files", "*.csv")])
    selected_files.set(files)
    file_label.config(text=f"{len(files)} files selected")

def start_automation():
    if not selected_files.get():
        messagebox.showwarning("Input Required", "Please select CSV files.")
        return

    folder_name = simpledialog.askstring("Output Folder", "Enter name for output folder:")
    if not folder_name:
        messagebox.showwarning("Input Required", "Please enter output folder name.")
        return

    log_box.delete(1.0, tk.END)
    progress_bar["value"] = 0

    options = {
        "missing": do_missing.get(),
        "duplicates": do_duplicates.get(),
        "cleaning": do_cleaning.get(),
        "merge": do_merge.get(),
        "plot": do_plot.get(),
        "export": do_export.get()
    }

    files = list(selected_files.get())
    project = PandasAutomation(files, options, folder_name, log_box, progress_bar, status_label)

    thread = threading.Thread(target=project.run_pipeline)
    thread.start()


app = tk.Tk()
app.title("Pandas CSV Automation System")
app.geometry("950x650")

selected_files = tk.Variable()

top_frame = tk.Frame(app)
top_frame.pack(pady=10)

tk.Button(top_frame, text="Select CSV Files", command=browse_files).grid(row=0, column=0, padx=5)
file_label = tk.Label(top_frame, text="No files selected")
file_label.grid(row=0, column=1, padx=5)

tk.Button(top_frame, text="Run Automation", command=start_automation,
          bg="green", fg="white", font=("Arial", 11)).grid(row=0, column=2, padx=5)

# -------- Action Selection -------- #

options_frame = tk.LabelFrame(app, text="Select Actions to Perform")
options_frame.pack(pady=10, fill="x")

do_missing = tk.BooleanVar(value=True)
do_duplicates = tk.BooleanVar(value=True)
do_cleaning = tk.BooleanVar(value=True)
do_merge = tk.BooleanVar(value=True)
do_plot = tk.BooleanVar(value=True)
do_export = tk.BooleanVar(value=True)

tk.Checkbutton(options_frame, text="Handle Missing Values", variable=do_missing).pack(anchor="w")
tk.Checkbutton(options_frame, text="Remove Duplicates", variable=do_duplicates).pack(anchor="w")
tk.Checkbutton(options_frame, text="Clean String Columns", variable=do_cleaning).pack(anchor="w")
tk.Checkbutton(options_frame, text="Merge Files", variable=do_merge).pack(anchor="w")
tk.Checkbutton(options_frame, text="Generate EDA Plot", variable=do_plot).pack(anchor="w")
tk.Checkbutton(options_frame, text="Export Clean Data", variable=do_export).pack(anchor="w")

progress_bar = ttk.Progressbar(app, length=700, mode="determinate")
progress_bar.pack(pady=10)

status_label = tk.Label(app, text="Waiting to start...", font=("Arial", 10))
status_label.pack()

log_box = scrolledtext.ScrolledText(app, width=110, height=18)
log_box.pack(pady=10)

app.mainloop()
