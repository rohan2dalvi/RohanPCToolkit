# Rohan PC Toolkit 🧹💻

A lightweight **Windows desktop maintenance app** built with Python and Tkinter.
Clean temporary files, monitor RAM, check disk space, and view basic system
diagnostics — all from one clean, dark-themed GUI, with every cleanup logged
to a timestamped log file.

**Author:** Rohan
**Version:** 1.0
**License:** MIT

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧹 **Junk Cleaner** | Scans and clears user & Windows TEMP folders, shows how much space is reclaimable before you clean |
| 📊 **RAM Monitor** | Live view of total / used / available physical memory |
| 💾 **Storage Analyzer** | Per-drive used/free space with progress bars |
| 🩺 **Diagnostics** | OS version, architecture, processor, Python version, system uptime |
| 📝 **Activity Log** | Every cleanup is recorded with a timestamp in `/logs`, viewable from inside the app |

## 📷 Screenshots

> _Add screenshots here once you've run the app — drag images into this section on GitHub,
> or place them in a `/screenshots` folder and reference them like:_
> `![Dashboard](screenshots/dashboard.png)`

## 🚀 Getting Started

### Requirements
- Windows 10 / 11
- Python 3.8+ (Tkinter is included with standard Python installs)

### Run it
```bash
git clone https://github.com/<your-username>/RohanPCToolkit.git
cd RohanPCToolkit
python main.py
```

No extra dependencies — it only uses the Python standard library.

## 🛡️ Safety Notes

- Only touches the **user TEMP** and **Windows TEMP** folders — never system files, the registry, or Prefetch.
- Prefetch cleaning is **intentionally excluded**: clearing it is a common myth and can actually slow down app launches, since Windows uses it to pre-load frequently used programs.
- Every file in use or locked by another process is safely **skipped**, not forced.
- Every cleanup run writes a full report to `logs/YYYY-MM-DD.log` so you always know exactly what was removed and when.

## 🗺️ Roadmap / Ideas

- [ ] Browser cache cleaning (per-browser, opt-in)
- [ ] Startup app manager
- [ ] Disk space treemap visualization
- [ ] Scheduled auto-clean (via Windows Task Scheduler)
- [ ] Dark/Light theme toggle

## 🤝 Contributing

This is a personal learning project by **Rohan** — suggestions and pull requests are welcome!
If you use or fork this project, a credit/link back is appreciated 🙏

## 📄 License

Released under the [MIT License](LICENSE) — see the LICENSE file for details.
