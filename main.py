"""
==========================================
 ROHAN PC TOOLKIT
 Windows Desktop Maintenance Application
==========================================

 Author:   Rohan
 Version:  1.0
 License:  MIT (see LICENSE file)
 Repo:     https://github.com/<your-username>/RohanPCToolkit

 Description:
     A lightweight Windows maintenance utility with a GUI.
     Lets you scan/clean temp files, monitor RAM, check disk
     usage, and view basic system diagnostics. Every cleanup
     action is recorded in a timestamped log file so you always
     have a record of what the tool did and when.
==========================================
"""

import os
import sys
import time
import shutil
import platform
import tempfile
import ctypes
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

# ==========================================
# APP METADATA
# ==========================================

APP_NAME = "ROHAN PC TOOLKIT"
VERSION = "1.0"
AUTHOR = "Rohan"

BG = "#101827"
PANEL = "#192538"
CARD = "#213149"
BLUE = "#2684FF"
GREEN = "#22C55E"
WHITE = "#F1F5F9"
MUTED = "#9AAAC0"

# Folder where this script lives -> logs go in a "logs" subfolder next to it
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")


class MemoryStatus(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


class Logger:
    """
    Simple, dependency-free logger.
    Writes one log file per calendar day into /logs, e.g.:
        logs/2026-11-28.log

    Every line is timestamped, so the log file becomes a running
    record of exactly what the toolkit did and when -- useful for
    your GitHub project and for your own peace of mind.
    """

    def __init__(self, log_dir):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        today = datetime.now().strftime("%Y-%m-%d")
        self.log_path = os.path.join(self.log_dir, f"{today}.log")

        # Write a session header each time the app starts
        self.write(f"{'=' * 50}")
        self.write(f"{APP_NAME} v{VERSION} started by {AUTHOR}")
        self.write(f"{'=' * 50}")

    def write(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] {message}"
        try:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            # Logging should never crash the app
            pass
        return line


class RohanToolkit:

    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1000x750")
        self.root.minsize(850, 650)
        try:
            self.root.state("zoomed")  # start maximized on Windows
        except tk.TclError:
            pass
        self.root.configure(bg=BG)

        self.logger = Logger(LOG_DIR)

        self.setup_styles()
        self.build_interface()
        self.refresh_all()

    # ---------- INTERFACE ----------

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TProgressbar",
            troughcolor=CARD,
            background=GREEN,
            thickness=12
        )

    def build_interface(self):

        header = tk.Frame(self.root, bg=PANEL, height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="ROHAN PC TOOLKIT",
            bg=PANEL,
            fg=WHITE,
            font=("Segoe UI", 22, "bold")
        ).pack(side="left", padx=25, pady=20)

        tk.Label(
            header,
            text=f"DESKTOP EDITION  |  V{VERSION}  |  BY {AUTHOR.upper()}",
            bg=PANEL,
            fg=GREEN,
            font=("Segoe UI", 9, "bold")
        ).pack(side="right", padx=25)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=20, pady=18)

        sidebar = tk.Frame(body, bg=PANEL, width=185)
        sidebar.pack(side="left", fill="y", padx=(0, 18))
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="CONTROL PANEL",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 10, "bold")
        ).pack(pady=20)

        self.main = tk.Frame(body, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)

        self.add_nav(sidebar, "Dashboard", self.show_dashboard)
        self.add_nav(sidebar, "Junk Cleaner", self.show_cleaner)
        self.add_nav(sidebar, "RAM Monitor", self.show_ram)
        self.add_nav(sidebar, "Storage", self.show_storage)
        self.add_nav(sidebar, "Diagnostics", self.show_diagnostics)
        self.add_nav(sidebar, "View Log File", self.show_log)

        self.add_nav(sidebar, "Refresh Data", self.refresh_all)

        self.status = tk.Label(
            self.root,
            text="Ready | ROHAN PC TOOLKIT",
            bg=PANEL,
            fg=MUTED,
            anchor="w",
            padx=15,
            pady=8
        )
        self.status.pack(fill="x", side="bottom")

        self.show_dashboard()

    def add_nav(self, parent, text, command):
        tk.Button(
            parent,
            text="  " + text,
            command=command,
            bg=PANEL,
            fg=WHITE,
            activebackground=BLUE,
            activeforeground=WHITE,
            relief="flat",
            anchor="w",
            padx=12,
            pady=13,
            font=("Segoe UI", 10),
            cursor="hand2"
        ).pack(fill="x", padx=7, pady=3)

    def clear_main(self):
        for widget in self.main.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle):
        tk.Label(
            self.main,
            text=title,
            bg=BG,
            fg=WHITE,
            font=("Segoe UI", 21, "bold")
        ).pack(anchor="w", pady=(5, 3))

        tk.Label(
            self.main,
            text=subtitle,
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(0, 20))

    def make_card(self, parent, title, value, description):
        card = tk.Frame(parent, bg=CARD, padx=17, pady=16)

        tk.Label(
            card, text=title, bg=CARD,
            fg=MUTED, font=("Segoe UI", 10)
        ).pack(anchor="w")

        tk.Label(
            card, text=value, bg=CARD,
            fg=WHITE, font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", pady=8)

        tk.Label(
            card, text=description, bg=CARD,
            fg=GREEN, font=("Segoe UI", 9)
        ).pack(anchor="w")

        return card

    def make_button(self, parent, text, command):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=BLUE,
            fg=WHITE,
            activebackground="#1766CC",
            activeforeground=WHITE,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=17,
            pady=10,
            cursor="hand2"
        )

    # ---------- RAM INFORMATION ----------

    def get_ram(self):
        if os.name != "nt":
            return None

        memory = MemoryStatus()
        memory.dwLength = ctypes.sizeof(memory)

        success = ctypes.windll.kernel32.GlobalMemoryStatusEx(
            ctypes.byref(memory)
        )

        if not success:
            return None

        total = memory.ullTotalPhys
        available = memory.ullAvailPhys
        used = total - available

        return {
            "total": total / (1024 ** 3),
            "used": used / (1024 ** 3),
            "available": available / (1024 ** 3),
            "percent": memory.dwMemoryLoad
        }

    # ---------- STORAGE INFORMATION ----------

    def get_drives(self):
        drives = []

        if os.name == "nt":
            mask = ctypes.windll.kernel32.GetLogicalDrives()

            for letter in range(26):
                if mask & (1 << letter):
                    path = chr(65 + letter) + ":\\"

                    try:
                        usage = shutil.disk_usage(path)
                        drives.append((path, usage))
                    except OSError:
                        pass

        return drives

    # ---------- CLEANER ----------

    def get_temp_folders(self):
        folders = [tempfile.gettempdir()]

        if os.name == "nt":
            folders.append(
                os.path.join(
                    os.environ.get("WINDIR", r"C:\Windows"),
                    "Temp"
                )
            )

        return list(dict.fromkeys(
            os.path.abspath(folder) for folder in folders
            if os.path.isdir(folder)
        ))

    def scan_temp(self):
        total_size = 0
        file_count = 0

        for folder in self.get_temp_folders():
            for current, dirs, files in os.walk(
                folder, topdown=True, followlinks=False
            ):
                dirs[:] = [
                    d for d in dirs
                    if not os.path.islink(os.path.join(current, d))
                ]

                for name in files:
                    path = os.path.join(current, name)

                    try:
                        if os.path.islink(path):
                            continue

                        total_size += os.path.getsize(path)
                        file_count += 1
                    except OSError:
                        pass

        return file_count, total_size

    def clean_temp(self):
        if not messagebox.askyesno(
            "Confirm Cleanup",
            "Clean temporary files from the user TEMP "
            "and Windows TEMP folders?\n\n"
            "Files currently in use or inaccessible will be skipped."
        ):
            return

        self.logger.write("Cleanup started by user")

        removed = 0
        freed = 0
        skipped = 0

        for folder in self.get_temp_folders():
            self.logger.write(f"Scanning folder: {folder}")

            for current, dirs, files in os.walk(
                folder, topdown=False, followlinks=False
            ):

                for name in files:
                    path = os.path.join(current, name)

                    try:
                        if os.path.islink(path):
                            continue

                        size = os.path.getsize(path)
                        os.remove(path)
                        removed += 1
                        freed += size

                    except OSError:
                        skipped += 1

                for name in dirs:
                    path = os.path.join(current, name)

                    try:
                        if not os.path.islink(path):
                            os.rmdir(path)
                    except OSError:
                        pass

        summary = (
            f"Cleanup finished -> files removed: {removed}, "
            f"space freed: {self.format_size(freed)}, "
            f"skipped (in use/locked): {skipped}"
        )
        self.logger.write(summary)

        self.status.config(text="Cleanup completed")

        messagebox.showinfo(
            "Cleanup Complete",
            f"Files removed: {removed}\n"
            f"Space freed: {self.format_size(freed)}\n"
            f"Skipped (in use): {skipped}\n\n"
            f"Full details saved to:\n{self.logger.log_path}"
        )

        self.show_cleaner()

    @staticmethod
    def format_size(size):
        units = ["B", "KB", "MB", "GB", "TB"]

        for unit in units:
            if size < 1024 or unit == "TB":
                return f"{size:.2f} {unit}"
            size /= 1024

    # ---------- DASHBOARD ----------

    def refresh_all(self):
        self.status.config(text="System information refreshed")
        self.show_dashboard()

    def show_dashboard(self):
        self.clear_main()
        self.heading(
            "System Dashboard",
            "Welcome to your Windows maintenance centre."
        )

        ram = self.get_ram()
        drives = self.get_drives()

        ram_value = (
            f"{ram['percent']}%" if ram else "N/A"
        )

        storage_value = (
            f"{len(drives)} Drives" if drives else "N/A"
        )

        cards = tk.Frame(self.main, bg=BG)
        cards.pack(fill="x")

        self.make_card(
            cards, "RAM USAGE", ram_value,
            "Physical memory usage"
        ).pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.make_card(
            cards, "STORAGE", storage_value,
            "Detected drives"
        ).pack(side="left", fill="both", expand=True, padx=8)

        self.make_card(
            cards, "VERSION", VERSION,
            "Toolkit edition"
        ).pack(side="left", fill="both", expand=True, padx=(8, 0))

        tk.Label(
            self.main,
            text="QUICK ACTIONS",
            bg=BG,
            fg=WHITE,
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", pady=(30, 12))

        self.make_button(
            self.main, "Open Junk Cleaner",
            self.show_cleaner
        ).pack(anchor="w", pady=5)

        self.make_button(
            self.main, "Check RAM Usage",
            self.show_ram
        ).pack(anchor="w", pady=5)

        self.make_button(
            self.main, "Analyze Storage",
            self.show_storage
        ).pack(anchor="w", pady=5)

        tk.Label(
            self.main,
            text=f"Built by {AUTHOR} for safe and simple Windows maintenance.",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=25)

    # ---------- CLEANER PAGE ----------

    def show_cleaner(self):
        self.clear_main()
        self.heading(
            "Junk Cleaner",
            "Analyze and clean temporary files."
        )

        file_count, size = self.scan_temp()

        self.make_card(
            self.main,
            "TEMPORARY FILES FOUND",
            str(file_count),
            "Files detected in temporary folders"
        ).pack(fill="x", pady=5)

        self.make_card(
            self.main,
            "POTENTIAL SPACE",
            self.format_size(size),
            "Estimated removable file size"
        ).pack(fill="x", pady=5)

        tk.Label(
            self.main,
            text="Locations:\n"
                 "1. Your Windows user TEMP folder\n"
                 "2. Windows system TEMP folder\n\n"
                 "Prefetch is intentionally excluded -- deleting it\n"
                 "does not speed up Windows and can slow first-launch\n"
                 "times for your apps.",
            bg=BG,
            fg=MUTED,
            justify="left",
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=20)

        self.make_button(
            self.main,
            "CLEAN TEMP FILES",
            self.clean_temp
        ).pack(anchor="w", pady=5)

    # ---------- RAM PAGE ----------

    def show_ram(self):
        self.clear_main()
        self.heading(
            "RAM Monitor",
            "Live physical memory information."
        )

        ram = self.get_ram()

        if not ram:
            tk.Label(
                self.main,
                text="RAM information unavailable.",
                bg=BG, fg=WHITE
            ).pack()
            return

        self.make_card(
            self.main, "TOTAL RAM",
            f"{ram['total']:.2f} GB",
            "Installed physical memory"
        ).pack(fill="x", pady=5)

        self.make_card(
            self.main, "USED RAM",
            f"{ram['used']:.2f} GB",
            f"{ram['percent']}% currently in use"
        ).pack(fill="x", pady=5)

        self.make_card(
            self.main, "AVAILABLE RAM",
            f"{ram['available']:.2f} GB",
            "Currently available physical memory"
        ).pack(fill="x", pady=5)

        ttk.Progressbar(
            self.main,
            maximum=100,
            value=ram["percent"]
        ).pack(fill="x", pady=20)

        self.make_button(
            self.main, "REFRESH RAM",
            self.show_ram
        ).pack(anchor="w")

        tk.Label(
            self.main,
            text="This monitor does not force-close processes "
                 "or modify Windows memory settings.",
            bg=BG, fg=MUTED, wraplength=550,
            justify="left"
        ).pack(anchor="w", pady=15)

    # ---------- STORAGE PAGE ----------

    def show_storage(self):
        self.clear_main()
        self.heading(
            "Storage Analyzer",
            "Check available and occupied drive space."
        )

        drives = self.get_drives()

        if not drives:
            tk.Label(
                self.main,
                text="No accessible drives detected.",
                bg=BG, fg=WHITE
            ).pack(anchor="w")
            return

        for drive, usage in drives:

            total = usage.total
            used = usage.used
            free = usage.free
            percent = (used / total * 100) if total else 0

            card = tk.Frame(
                self.main, bg=CARD, padx=15, pady=12
            )
            card.pack(fill="x", pady=7)

            tk.Label(
                card,
                text=f"DRIVE {drive}",
                bg=CARD, fg=WHITE,
                font=("Segoe UI", 12, "bold")
            ).pack(anchor="w")

            tk.Label(
                card,
                text=f"Used: {self.format_size(used)}   |   "
                     f"Free: {self.format_size(free)}",
                bg=CARD, fg=MUTED
            ).pack(anchor="w", pady=7)

            ttk.Progressbar(
                card, maximum=100, value=percent
            ).pack(fill="x", pady=5)

            tk.Label(
                card,
                text=f"Total: {self.format_size(total)} "
                     f"| {percent:.1f}% occupied",
                bg=CARD, fg=GREEN
            ).pack(anchor="w")

        self.make_button(
            self.main, "REFRESH STORAGE",
            self.show_storage
        ).pack(anchor="w", pady=12)

    # ---------- DIAGNOSTICS PAGE ----------

    def show_diagnostics(self):
        self.clear_main()
        self.heading(
            "System Diagnostics",
            "Basic information about your computer."
        )

        windows = platform.platform()
        processor = platform.processor() or "Not reported"

        uptime = "Unavailable"

        if os.name == "nt":
            try:
                seconds = ctypes.windll.kernel32.GetTickCount64() / 1000
                uptime = str(timedelta(seconds=int(seconds)))
            except Exception:
                pass

        information = [
            ("Computer Name", platform.node()),
            ("Operating System", windows),
            ("Windows Architecture", platform.machine()),
            ("Processor", processor),
            ("Python Version", platform.python_version()),
            ("System Uptime", uptime),
        ]

        for label, value in information:
            card = tk.Frame(
                self.main, bg=CARD, padx=13, pady=10
            )
            card.pack(fill="x", pady=4)

            tk.Label(
                card,
                text=label,
                bg=CARD, fg=MUTED,
                font=("Segoe UI", 9)
            ).pack(anchor="w")

            tk.Label(
                card,
                text=value,
                bg=CARD, fg=WHITE,
                font=("Segoe UI", 10, "bold"),
                wraplength=600,
                justify="left"
            ).pack(anchor="w", pady=3)

        self.make_button(
            self.main, "REFRESH DIAGNOSTICS",
            self.show_diagnostics
        ).pack(anchor="w", pady=12)

    # ---------- LOG VIEWER PAGE ----------

    def show_log(self):
        self.clear_main()
        self.heading(
            "Activity Log",
            "Every cleanup this toolkit has run, with timestamps."
        )

        tk.Label(
            self.main,
            text=f"Log file: {self.logger.log_path}",
            bg=BG, fg=MUTED,
            font=("Segoe UI", 9),
            wraplength=850,
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        text_frame = tk.Frame(self.main, bg=CARD)
        text_frame.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")

        text_widget = tk.Text(
            text_frame,
            bg=CARD,
            fg=WHITE,
            insertbackground=WHITE,
            wrap="word",
            font=("Consolas", 10),
            yscrollcommand=scrollbar.set,
            relief="flat",
            padx=10,
            pady=10
        )
        text_widget.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=text_widget.yview)

        try:
            with open(self.logger.log_path, "r", encoding="utf-8") as f:
                content = f.read()
        except OSError:
            content = "No log entries yet."

        text_widget.insert("1.0", content)
        text_widget.config(state="disabled")

        self.make_button(
            self.main, "REFRESH LOG",
            self.show_log
        ).pack(anchor="w", pady=12)


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":

    if os.name != "nt":
        print("This application is designed for Windows.")
        sys.exit(1)

    root = tk.Tk()
    app = RohanToolkit(root)
    root.mainloop()
