# ساعة أرقام فقط بخلفية شفافة - ويندوز
# السحب بالماوس: تحريك | نقر مزدوج: إغلاق | كليك يمين: الإعدادات
import tkinter as tk
from tkinter import colorchooser
from datetime import datetime, timezone, timedelta
import json, os, sys
try:
    import winreg
except ImportError:
    winreg = None

# توقيت الجزائر (برج بوعريريج): UTC+1 طوال السنة
ALGERIA = timezone(timedelta(hours=1))
KEY = "#010101"  # هذا اللون يصبح شفافًا
APPDIR = os.path.join(os.environ.get("APPDATA", os.path.dirname(os.path.abspath(__file__))), "ClockWidget")
os.makedirs(APPDIR, exist_ok=True)
CONFIG = os.path.join(APPDIR, "settings.json")
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

def autostart_cmd():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    exe = sys.executable.replace("python.exe", "pythonw.exe")
    return f'"{exe}" "{os.path.abspath(__file__)}"'

def get_autostart():
    if not winreg:
        return False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, "ClockWidget")
            return True
    except OSError:
        return False

def set_autostart(on):
    if not winreg:
        return
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if on:
                winreg.SetValueEx(k, "ClockWidget", 0, winreg.REG_SZ, autostart_cmd())
            else:
                winreg.DeleteValue(k, "ClockWidget")
    except OSError:
        pass

settings = {"size": 64, "color": "#ffffff", "eastern": False,
            "h24": False, "suffix": True, "seconds": False, "x": 100, "y": 100,
            "layer": "top", "lock": False}
try:
    with open(CONFIG, encoding="utf-8") as f:
        settings.update(json.load(f))
except Exception:
    pass

def save():
    settings["x"], settings["y"] = root.winfo_x(), root.winfo_y()
    try:
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False)
    except Exception:
        pass

root = tk.Tk()
root.overrideredirect(True)
root.configure(bg=KEY)
try:
    root.attributes("-transparentcolor", KEY)
except tk.TclError:
    pass

box = tk.Frame(root, bg=KEY)
box.pack(padx=10, pady=5)
label = tk.Label(box, bg=KEY)
label.pack(side="right")
suffix = tk.Label(box, bg=KEY)

def apply_layer():
    root.attributes("-topmost", settings["layer"] == "top")
    if settings["layer"] == "bottom":
        root.lower()

def apply_style():
    s, c = settings["size"], settings["color"]
    label.config(font=("Segoe UI", s, "bold"), fg=c)
    suffix.config(font=("Segoe UI", max(8, round(s * 0.375)), "bold"), fg=c)
    suffix.pack_forget()
    if settings["suffix"] and not settings["h24"]:
        suffix.pack(side="right", anchor="s", pady=(0, round(s * 0.22)))

def tick():
    t = datetime.now(ALGERIA)
    h = t.hour if settings["h24"] else (t.hour % 12 or 12)
    s = f"{h}:{t.minute:02d}"
    if settings["seconds"]:
        s += f":{t.second:02d}"
    if settings["eastern"]:
        s = s.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
    label.config(text=s)
    suffix.config(text="صباحًا" if t.hour < 12 else "مساءً")
    if settings["layer"] == "bottom":
        root.lower()
    root.after(500, tick)

# ---- قائمة الإعدادات (كليك يمين) ----
def change_size(delta):
    settings["size"] = max(16, min(300, settings["size"] + delta))
    apply_style(); save()

def pick_color():
    c = colorchooser.askcolor(color=settings["color"], title="اختر لون الأرقام")[1]
    if c:
        settings["color"] = c
        apply_style(); save()

vars_ = {k: tk.BooleanVar(value=settings[k]) for k in ("eastern", "h24", "suffix", "seconds")}

def toggle(k):
    settings[k] = vars_[k].get()
    apply_style(); save()

menu = tk.Menu(root, tearoff=0)
menu.add_command(label="تكبير الأرقام", command=lambda: change_size(8))
menu.add_command(label="تصغير الأرقام", command=lambda: change_size(-8))
menu.add_command(label="تغيير اللون...", command=pick_color)
menu.add_separator()
menu.add_checkbutton(label="أرقام عربية ٠١٢", variable=vars_["eastern"], command=lambda: toggle("eastern"))
menu.add_checkbutton(label="نظام 24 ساعة", variable=vars_["h24"], command=lambda: toggle("h24"))
menu.add_checkbutton(label="إظهار صباحًا / مساءً", variable=vars_["suffix"], command=lambda: toggle("suffix"))
menu.add_checkbutton(label="إظهار الثواني", variable=vars_["seconds"], command=lambda: toggle("seconds"))
menu.add_separator()
layer_var = tk.StringVar(value=settings["layer"])
lock_var = tk.BooleanVar(value=settings["lock"])

def set_layer():
    settings["layer"] = layer_var.get()
    apply_layer(); save()

def set_lock():
    settings["lock"] = lock_var.get()
    save()

menu.add_radiobutton(label="فوق التطبيقات", variable=layer_var, value="top", command=set_layer)
menu.add_radiobutton(label="تحت التطبيقات (على سطح المكتب)", variable=layer_var, value="bottom", command=set_layer)
menu.add_checkbutton(label="قفل الموقع", variable=lock_var, command=set_lock)
auto_var = tk.BooleanVar(value=get_autostart())
menu.add_checkbutton(label="تشغيل مع الويندوز", variable=auto_var, command=lambda: set_autostart(auto_var.get()))
menu.add_separator()
menu.add_command(label="إغلاق الساعة", command=root.destroy)

def show_menu(e):
    try:
        menu.tk_popup(e.x_root, e.y_root)
    finally:
        menu.grab_release()

# ---- السحب والإغلاق ----
def start(e):
    root._dx, root._dy = e.x, e.y

def move(e):
    if settings["lock"]:
        return
    root.geometry(f"+{root.winfo_x() + e.x - root._dx}+{root.winfo_y() + e.y - root._dy}")

for w in (box, label, suffix):
    w.bind("<Button-1>", start)
    w.bind("<B1-Motion>", move)
    w.bind("<ButtonRelease-1>", lambda e: save())
    w.bind("<Double-Button-1>", lambda e: root.destroy())
    w.bind("<Button-3>", show_menu)

root.geometry(f"+{settings['x']}+{settings['y']}")
apply_layer()
apply_style()
tick()
root.mainloop()
