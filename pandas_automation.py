import os
import pandas as pd
import numpy as np
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import matplotlib.pyplot as plt
import threading


class PandasAutomation:

    def __init__(self, folder_path, log_box, progress):
        self.folder_path = folder_path
        self.dataframes = []
        self.final_df = None
        self.log_box = log_box
        self.progress = progress

    def log(self, message):
        self.log_box.insert(tk.END, message + "\n")
        self.log_box.see(tk.END)
        self.log_box.update()

    def update_progress(self, value):
        self.progress['value'] = value
        self.progress.update()

    def load_csv_files(self):
        self.log("Loading CSV files...")
        files = [f for f in os.listdir(self.folder_path) if f.endswith(".csv")]

        if not files:
            self.log("No CSV files found in the selected folder.")
            return

        for file in files:
            try:
                path = os.path.join(self.folder_path, file)
                df = pd.read_csv(path)
                self.dataframes.append(df)
                self.log(f"Loaded: {file} | Shape: {df.shape}")
            except Exception as e:
                self.log(f"Error loading {file}: {e}")

    def handle_missing_values(self):
        self.log("Handling missing values...")
        for i, df in enumerate(self.dataframes):
            for col in df.select_dtypes(include=np.number).columns:
                df[col] = df[col].fillna(df[col].median())
            for col in df.select_dtypes(include='object').columns:
                df[col] = df[col].fillna(df[col].mode()[0])
            self.dataframes[i] = df

    def remove_duplicates(self):
        self.log("Removing duplicates...")
        for i in range(len(self.dataframes)):
            before = len(self.dataframes[i])
            self.dataframes[i] = self.dataframes[i].drop_duplicates()
            after = len(self.dataframes[i])
            self.log(f"Dataset {i+1}: {before - after} duplicates removed")

    def clean_strings(self):
        self.log("Cleaning string columns...")
        for i, df in enumerate(self.dataframes):
            for col in df.select_dtypes(include='object').columns:
                df[col] = df[col].str.lower().str.strip()
            self.dataframes[i] = df

    def merge_files(self):
        if not self.dataframes:
            self.log("No data to merge.")
            return
        self.log("Merging all CSV files...")
        self.final_df = pd.concat(self.dataframes, ignore_index=True)
        self.log(f"Final merged shape: {self.final_df.shape}")

    def generate_eda(self):
        self.log("Generating EDA summary...")
        summary = self.final_df.describe(include='all')
        summary.to_csv("eda_summary.csv")
        self.log("EDA summary saved as eda_summary.csv")

    def plot_missing(self):
        self.log("Saving missing value plot...")
        self.final_df.isnull().sum().plot(kind='bar')
        plt.title("Missing Values Per Column")
        plt.tight_layout()
        plt.savefig("missing_values.png")
        plt.close()
        self.log("Missing values plot saved as missing_values.png")

    def export_data(self):
        filename = f"cleaned_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        self.final_df.to_csv(filename, index=False)
        self.log(f"Cleaned data exported as: {filename}")

    def run_pipeline(self):
        self.log("----- Automation Started -----")
        self.update_progress(10)

        self.load_csv_files()
        self.update_progress(30)

        self.handle_missing_values()
        self.update_progress(45)

        self.remove_duplicates()
        self.update_progress(60)

        self.clean_strings()
        self.update_progress(75)

        self.merge_files()
        self.update_progress(85)

        self.generate_eda()
        self.plot_missing()
        self.export_data()

        self.update_progress(100)
        self.log("----- Automation Completed Successfully -----")


# GUI PART #

def browse_folder():
    folder = filedialog.askdirectory()
    folder_path.set(folder)

def start_process():
    if not folder_path.get():
        messagebox.showwarning("Input Required", "Please select a folder containing CSV files.")
        return

    log_box.delete(1.0, tk.END)
    progress['value'] = 0

    project = PandasAutomation(folder_path.get(), log_box, progress)

    thread = threading.Thread(target=project.run_pipeline)
    thread.start()


app = tk.Tk()
app.title("Pandas CSV Automation System")
app.geometry("800x550")

folder_path = tk.StringVar()

tk.Label(app, text="Select Folder Containing CSV Files:", font=("Arial", 12)).pack(pady=10)
tk.Entry(app, textvariable=folder_path, width=65).pack(pady=5)
tk.Button(app, text="Browse", command=browse_folder).pack(pady=5)

tk.Button(app, text="Run Automation", command=start_process, bg="green", fg="white", font=("Arial", 11)).pack(pady=10)

progress = ttk.Progressbar(app, orient="horizontal", length=600, mode="determinate")
progress.pack(pady=10)

log_box = scrolledtext.ScrolledText(app, width=95, height=18)
log_box.pack(pady=10)

app.mainloop()
