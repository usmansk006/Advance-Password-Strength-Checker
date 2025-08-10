import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, Toplevel, filedialog
import requests  # Fallback for HTTP requests
try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
import asyncio
import pyperclip
import random
import string
from zxcvbn import zxcvbn
import hashlib
import webbrowser
import os
from PIL import Image  # Added for image support

# Set customtkinter appearance
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# Track open windows to prevent overlap
open_windows = []

# Save HTML content to a file
HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Project Information</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      background-color: #f6f6f6;
      padding: 30px;
      color: #333;
    }
    .container {
      max-width: 800px;
      margin: auto;
      background-color: #fff;
      padding: 30px;
      border-radius: 10px;
      box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
      position: relative;
    }
    .top-right-logo {
      position: absolute;
      top: 20px;
      right: 20px;
    }
    .top-right-logo img {
      height: 60px;
      width: auto;
    }
    h2 {
      color: #000;
      margin-bottom: 10px;
    }
    p {
      line-height: 1.6;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 15px;
      margin-bottom: 30px;
    }
    table, th, td {
      border: 1px solid #ccc;
    }
    th, td {
      padding: 12px 15px;
      text-align: left;
    }
    th {
      background-color: #f2f2f2;
    }
    .section-title {
      font-weight: bold;
      font-size: 18px;
      margin-top: 40px;
      margin-bottom: 10px;
      border-bottom: 2px solid #000;
      padding-bottom: 5px;
    }
    .highlight {
      font-weight: bold;
    }
    .completed {
      color: green;
      font-weight: bold;
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="top-right-logo">
      <img src="https://images.safarcabby.com/car-rentals/supraja-technologies-vijayawada-andhra-pradesh-43571-18245.png" alt="Company Logo" />
    </div>
    <h2>Project Information</h2>
    <p>This project was developed by <strong>Shaik Usman Sharif</strong> as part of a <span class="highlight">Cyber Security Internship</span>. This project is designed to <strong> Secure the Organizations in Real World from Cyber Frauds performed by Hackers</p>

    <div class="section-title">Project Details</div>
    <table>
      <tr><th>Project Details</th><th>Value</th></tr>
      <tr><td>Project Name</td><td>Advance Password Strength Checker</td></tr>
      <tr><td>Project Description</td><td>Developing Password Strength Checker to Know the Strength of the Passwords to avoid Cyber Attacks</td></tr>
      <tr><td>Project Start Date</td><td>20-7-2025</td></tr>
      <tr><td>Project End Date</td><td>30-7-2025</td></tr>
      <tr><td>Project Status</td><td class="completed">Completed</td></tr>
    </table>

    <div class="section-title">Developer Details</div>
    <table>
      <tr><th>Name</th><th>Employee ID</th><th>Email</th></tr>
      <tr><td>Shaik Usman Sharif</td><td>ST#IS#7793</td><td>usmansk7981@gmail.com</td></tr>
      <tr><td>Y.Kiran</td><td>ST#IS#7797</td><td>srikiransaiyarramsetti@gmail.com</td></tr>
      <tr><td>T.Nagakalyan</td><td>ST#IS#7795</td><td>nagakalyan799@gmail.com</td></tr>
      <tr><td>M.SaiTeja</td><td>ST#IS#7789</td><td>click8sai@gmail.com</td></tr>
      <tr><td>prakesh</td><td>ST#IS#7787</td><td>skussu65@gmail.com</td></tr>
    </table>

    <div class="section-title">Company Details</div>
    <table>
      <tr><th>Company</th><th>Value</th></tr>
      <tr><td>Name</td><td>Supraja Technologies</td></tr>
      <tr><td>Email</td><td>contact@suprajatechnologies.com</td></tr>
    </table>
  </div>
</body>
</html>
"""

# Save the HTML content to a file
def save_project_info_html():
    html_file_path = os.path.join(os.path.dirname(__file__), "project_info.html")
    with open(html_file_path, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)
    return html_file_path

# --------------- Tooltip Class --------------- #
class Tooltip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        self.widget.bind("<Enter>", self.show_tip)
        self.widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event):
        if self.tip_window:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height()
        self.tip_window = tw = Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(tw, text=self.text, bg="#FFFFFF", fg="#003087", relief=tk.SOLID, borderwidth=1, font=("Arial", 10))
        label.pack()

    def hide_tip(self, event):
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None

# --------------- Password Generation and Checking --------------- #
def generate_password(length):
    chars = string.ascii_letters + string.digits + string.punctuation
    return ''.join(random.choice(chars) for _ in range(length))

def insert_password():
    length = int(length_var.get())
    pwd_var.set(generate_password(length))

async def check_hibp_async(password):
    sha1 = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix = sha1[:5]
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api.pwnedpasswords.com/range/{prefix}") as res:
                if res.status != 200:
                    return "❌ HIBP API error"
                suffixes = (await res.text()).splitlines()
                for line in suffixes:
                    if sha1[5:] in line:
                        return "⚠ Found in breaches!"
                return "✅ Not found"
    except aiohttp.ClientError:
        return "⚠ Error checking HIBP"

def check_hibp_sync(password):
    sha1 = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix = sha1[:5]
    try:
        res = requests.get(f"https://api.pwnedpasswords.com/range/{prefix}")
        if res.status_code != 200:
            return "❌ HIBP API error"
        suffixes = res.text.splitlines()
        for line in suffixes:
            if sha1[5:] in line:
                return "⚠ Found in breaches!"
        return "✅ Not found"
    except requests.RequestException:
        return "⚠ Error checking HIBP"

def check_password():
    password = pwd_var.get()
    if not password:
        messagebox.showerror("Error", "Enter a password first.")
        result_text.configure(state="normal")
        result_text.delete("0.0", "end")
        result_text.configure(state="disabled")
        return

    result = zxcvbn(password)
    score = result["score"]
    crack = result["crack_times_display"]
    suggestions = result["feedback"]["suggestions"]

    if AIOHTTP_AVAILABLE:
        loop = asyncio.get_event_loop()
        breach_status = loop.run_until_complete(check_hibp_async(password))
    else:
        breach_status = check_hibp_sync(password)

    display = [
        f"🔐 Your Password: {password}",
        f"⚙ Score: {score}/4",
        f"🔍 Crack Times:",
        f"  - Online slow: {crack['online_throttling_100_per_hour']}",
        f"  - Online fast: {crack['online_no_throttling_10_per_second']}",
        f"  - Offline (slow hash): {crack['offline_slow_hashing_1e4_per_second']}",
        f"  - Offline (fast hash): {crack['offline_fast_hashing_1e10_per_second']}",
        f"🧠 Suggestions: {', '.join(suggestions) if suggestions else 'None'}",
        f"🛡 Breach Check: {breach_status}"
    ]

    password_history.append(display)
    animate_typing(display)

# --------------- Main App --------------- #
root = ctk.CTk()
root.title("Password Strength Checker")
root.geometry("500x600")
root.minsize(400, 400)
root.configure(fg_color="#FFFFFF")

# ---------- Fonts & Colors ---------- #
FONT_TITLE = ("Helvetica", 20, "bold")
FONT_LABEL = ("Arial", 12)
FONT_BUTTON = ("Arial", 12, "bold")
FONT_RESULT = ("Consolas", 11)
TEXT_COLOR = "#003087"
BUTTON_COLOR = "#003087"

# --------------- Password History Storage --------------- #
password_history = []
HISTORY_PASSWORD = ["secure123"]

# Function to calculate non-overlapping window position
def get_non_overlapping_position(width, height):
    base_x = root.winfo_rootx() + root.winfo_width() + 10
    base_y = root.winfo_rooty()
    offset = 30
    for i, win in enumerate(open_windows):
        if not win.winfo_exists():
            continue
        base_x += offset
        base_y += offset
    return base_x, base_y

# Function to create a Toplevel with non-overlapping position and popup behavior
def create_toplevel(title, geometry):
    top = ctk.CTkToplevel(root)
    top.title(title)
    width, height = map(int, geometry.split('x'))
    x, y = get_non_overlapping_position(width, height)
    top.geometry(f"{geometry}+{x}+{y}")
    top.configure(fg_color="#FFFFFF")
    top.lift()
    top.focus_force()
    open_windows.append(top)
    def on_close():
        if top in open_windows:
            open_windows.remove(top)
        top.destroy()
    top.protocol("WM_DELETE_WINDOW", on_close)
    return top

# --------------- Top Frame (Logo, Project Info, History Buttons) --------------- #
top_frame = ctk.CTkFrame(root, fg_color="#FFFFFF", corner_radius=10)
top_frame.pack(fill="x", padx=20, pady=15)

# Logo (Top-Left, using Supraja Technologies image placeholder)
try:
    logo_image = ctk.CTkImage(Image.open("supraja_logo.png"), size=(100, 40))  # Adjust size as needed
    logo_label = ctk.CTkLabel(top_frame, image=logo_image, text="", fg_color="#FFFFFF")
except FileNotFoundError:
    logo_label = ctk.CTkLabel(top_frame, text="Logo", font=("Arial", 20), text_color="#003087", fg_color="#FFFFFF", width=100, height=40)
logo_label.pack(side="left", padx=5)

# Project Info Button (Top-Right, opens local HTML file)
def show_info():
    html_file_path = save_project_info_html()
    webbrowser.open(f"file://{os.path.abspath(html_file_path)}")

info_btn_top = ctk.CTkButton(top_frame, text="Project Info", font=("Arial", 12, "italic"), text_color="#003087", 
                             fg_color="#e8ecef", hover_color="#d1d5db", corner_radius=8, command=show_info)
info_btn_top.pack(side="right", padx=10, pady=6)
Tooltip(info_btn_top, "Open project information")

# History Button (Top-Right, beside Project Info, with only logo)
def show_history_password_prompt():
    prompt = create_toplevel("Enter History Password", "300x200")
    ctk.CTkLabel(prompt, text="Enter Password:", font=FONT_LABEL, text_color=TEXT_COLOR).pack(pady=10)
    pwd_entry = ctk.CTkEntry(prompt, show="*", font=("Arial", 12), width=200, height=35, corner_radius=10)
    pwd_entry.pack(pady=10)

    def verify_password():
        if pwd_entry.get() == HISTORY_PASSWORD[0]:
            prompt.destroy()
            show_history_management()
        else:
            messagebox.showerror("Error", "Incorrect password!")
            pwd_entry.delete(0, "end")

    submit_btn = ctk.CTkButton(prompt, text="Submit", font=FONT_BUTTON, width=120, height=35, corner_radius=10, command=verify_password)
    submit_btn.pack(pady=10)
    pwd_entry.bind('<Return>', lambda event: verify_password())  # Bind Enter key to submit

history_btn_top = ctk.CTkButton(top_frame, text="📜", font=("Arial", 16), text_color="#003087", 
                                fg_color="transparent", hover_color="#d1d5db", corner_radius=8, width=40, height=40, command=show_history_password_prompt)
history_btn_top.pack(side="right", padx=5, pady=6)
Tooltip(history_btn_top, "Manage password history (password protected)")

# --------------- Glowing Header --------------- #
header_frame = ctk.CTkFrame(root, fg_color="#FFFFFF", corner_radius=0)
header_frame.pack(pady=5)
title_label = ctk.CTkLabel(header_frame, text="Password Strength Checker", font=FONT_TITLE, text_color=TEXT_COLOR)
title_label.pack(side="left", padx=2)

def animate_title(step=0):
    colors = ["#003087", "#0056b3", "#007bff", "#0056b3"]
    title_label.configure(text_color=colors[step % len(colors)])
    root.after(1000, lambda: animate_title(step + 1))

animate_title()

# --------------- Main Content Frame (Grid Layout) --------------- #
content_frame = ctk.CTkFrame(root, fg_color="#FFFFFF", corner_radius=10)
content_frame.pack(padx=20, pady=10, fill="both", expand=True)
content_frame.grid_columnconfigure(0, weight=1)
content_frame.grid_columnconfigure(1, weight=1)
content_frame.grid_rowconfigure(4, weight=1)

# --------------- Password Input & Generate Dropdown --------------- #
pwd_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
pwd_frame.grid(row=1, column=0, columnspan=2, pady=10)
ctk.CTkLabel(pwd_frame, text="Enter Password:", font=FONT_LABEL, text_color=TEXT_COLOR).pack(side="left", padx=10)

# Password Entry
pwd_var = tk.StringVar()
pwd_entry = ctk.CTkEntry(pwd_frame, textvariable=pwd_var, font=("Arial", 12), width=260, height=35, show="*", corner_radius=10)
pwd_entry.pack(side="left", padx=5)
Tooltip(pwd_entry, "Enter your password to check its strength")

# Show Password Button inside Entry
show_password_state = tk.BooleanVar(value=False)
try:
    # Load eye icons (ensure eye.png and eye_closed.png are in the script's directory)
    eye_open = ctk.CTkImage(Image.open("eye.png"), size=(20, 20))
    eye_closed = ctk.CTkImage(Image.open("eye_closed.png"), size=(20, 20))
except FileNotFoundError:
    # Fallback to text-based icons if images are unavailable
    eye_open = None
    eye_closed = None

def toggle_password():
    show_password_state.set(not show_password_state.get())
    pwd_entry.configure(show="" if show_password_state.get() else "*")
    show_password_btn.configure(image=eye_open if show_password_state.get() else eye_closed,
                              text="👁" if show_password_state.get() else "👁‍🗨" if not eye_open else "")

# Create a frame to hold the button inside the entry area
show_password_frame = ctk.CTkFrame(pwd_frame, fg_color="transparent", width=35, height=35)
show_password_frame.pack(side="left", padx=(0, 5))  # Positioned right after the entry

show_password_btn = ctk.CTkButton(
    show_password_frame,
    text="👁‍🗨" if not eye_closed else "",
    image=eye_closed if eye_closed else None,
    font=("Arial", 12),
    width=30,
    height=30,
    fg_color="transparent",
    hover_color="#d1d5db",
    corner_radius=5,
    command=toggle_password
)
show_password_btn.pack()
Tooltip(show_password_btn, "Toggle password visibility")

# Password Length Dropdown
length_var = tk.StringVar(value="16")
length_combobox = ctk.CTkComboBox(pwd_frame, values=["8", "12", "16", "20", "24", "28", "32"], variable=length_var, 
                                  width=80, height=35, font=("Arial", 12), corner_radius=10)
length_combobox.pack(side="left", padx=5)
Tooltip(length_combobox, "Select password length")

# --------------- Button Frame for Copy and Generate --------------- #
button_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
button_frame.grid(row=2, column=0, columnspan=2, pady=10)

# Copy to Clipboard
def copy_password():
    password = pwd_var.get()
    if password:
        pyperclip.copy(password)
        messagebox.showinfo("Copied", "Password copied to clipboard! It will be cleared in 10 seconds.")
        root.after(10000, lambda: pyperclip.copy(""))
    else:
        messagebox.showerror("Error", "No password to copy!")

copy_btn = ctk.CTkButton(button_frame, text="Copy to Clipboard", font=FONT_BUTTON, width=120, height=35, corner_radius=10, command=copy_password, fg_color=BUTTON_COLOR)
copy_btn.pack(side="left", padx=10)
Tooltip(copy_btn, "Copy the password to your clipboard (Ctrl+C)")

# Generate Button
gen_btn = ctk.CTkButton(button_frame, text="Generate", font=FONT_BUTTON, width=120, height=35, corner_radius=10, 
                        fg_color=BUTTON_COLOR, command=lambda: insert_password())
gen_btn.pack(side="left", padx=10)
Tooltip(gen_btn, "Generate a random password of selected length")

# --------------- History Management Window --------------- #
def show_history_management():
    top = create_toplevel("Password History Management", "500x400")
    ctk.CTkLabel(top, text="PASSWORD HISTORY MANAGEMENT", font=("Helvetica", 16, "bold"), text_color="#003087").pack(pady=10)

    # History Display
    text_area = ctk.CTkTextbox(top, font=FONT_RESULT, text_color=TEXT_COLOR, wrap="word", height=150, corner_radius=10)
    text_area.pack(padx=10, pady=10, fill="both", expand=True)
    text_area.configure(state="normal")
    if not password_history:
        text_area.insert("end", "No passwords analyzed yet.")
    else:
        for idx, entry in enumerate(password_history, 1):
            text_area.insert("end", f"Password {idx}:\n")
            text_area.insert("end", "\n".join(entry) + "\n\n")
    text_area.configure(state="disabled")

    # Button Frame for side-by-side buttons
    button_frame = ctk.CTkFrame(top, fg_color="transparent")
    button_frame.pack(pady=5)

    # Change History Password
    def change_history_password():
        change_window = create_toplevel("Change History Password", "300x250")
        current_frame = ctk.CTkFrame(change_window, fg_color="#e8ecef", corner_radius=10)
        current_frame.pack(pady=5, padx=10, fill="x")
        ctk.CTkLabel(current_frame, text="Current Password:", font=FONT_LABEL, text_color=TEXT_COLOR).pack(pady=5, padx=5)
        current_pwd = ctk.CTkEntry(current_frame, show="*", font=("Arial", 12), width=200, height=35, corner_radius=10)
        current_pwd.pack(pady=5, padx=5)

        new_frame = ctk.CTkFrame(change_window, fg_color="#e8ecef", corner_radius=10)
        new_frame.pack(pady=5, padx=10, fill="x")
        ctk.CTkLabel(new_frame, text="New Password:", font=FONT_LABEL, text_color=TEXT_COLOR).pack(pady=5, padx=5)
        new_pwd = ctk.CTkEntry(new_frame, show="*", font=("Arial", 12), width=200, height=35, corner_radius=10)
        new_pwd.pack(pady=5, padx=5)

        def update_password():
            if current_pwd.get() == HISTORY_PASSWORD[0]:
                if new_pwd.get():
                    HISTORY_PASSWORD[0] = new_pwd.get()
                    messagebox.showinfo("Success", "History password updated!")
                    change_window.destroy()
                else:
                    messagebox.showerror("Error", "New password cannot be empty!")
            else:
                messagebox.showerror("Error", "Incorrect current password!")
                current_pwd.delete(0, "end")

        ctk.CTkButton(change_window, text="Update Password", font=FONT_BUTTON, width=120, height=35, corner_radius=10, command=update_password, fg_color=BUTTON_COLOR).pack(pady=10)

    ctk.CTkButton(button_frame, text="Change Password", font=FONT_BUTTON, width=120, height=35, corner_radius=10, command=change_history_password, fg_color=BUTTON_COLOR).pack(side="left", padx=5)

    # Import History
    def import_history():
        file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content == "No passwords analyzed yet.":
                        password_history.clear()
                    else:
                        entries = content.split("\n\n")
                        password_history.clear()
                        for entry in entries:
                            if entry.startswith("Password"):
                                lines = entry.strip().split("\n")[1:]
                                if lines:
                                    password_history.append(lines)
                text_area.configure(state="normal")
                text_area.delete("1.0", "end")
                if not password_history:
                    text_area.insert("end", "No passwords analyzed yet.")
                else:
                    for idx, entry in enumerate(password_history, 1):
                        text_area.insert("end", f"Password {idx}:\n")
                        text_area.insert("end", "\n".join(entry) + "\n\n")
                text_area.configure(state="disabled")
                messagebox.showinfo("Success", "History imported successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import history: {str(e)}")

    ctk.CTkButton(button_frame, text="Import History", font=FONT_BUTTON, width=120, height=35, corner_radius=10, command=import_history, fg_color=BUTTON_COLOR).pack(side="left", padx=5)

# --------------- Result Display --------------- #
result_frame = ctk.CTkFrame(content_frame, fg_color="#e8ecef", corner_radius=10)
result_frame.grid(row=4, column=0, columnspan=2, padx=10, pady=15, sticky="nsew")
result_text = ctk.CTkTextbox(result_frame, font=FONT_RESULT, text_color=TEXT_COLOR, wrap="word", height=200, corner_radius=10)
result_text.pack(padx=10, pady=10, fill="both", expand=True)
result_text.configure(state="disabled")

# --------------- Typing Animation for Result Display --------------- #
def animate_typing(display_text, stage=0, line_idx=0, char_idx=0, current_text=""):
    if stage == 0:
        result_text.configure(state="normal")
        result_text.delete("0.0", "end")
        result_text.insert("end", "Analyzing...")
        result_text.configure(state="disabled")
        root.after(500, lambda: animate_typing(display_text, stage=1))
        return

    if line_idx >= len(display_text):
        result_text.configure(state="normal")
        result_text.delete("0.0", "end")
        result_text.insert("end", current_text)
        result_text.configure(state="disabled")
        return

    current_line = display_text[line_idx]
    if char_idx < len(current_line):
        result_text.configure(state="normal")
        result_text.delete("0.0", "end")
        result_text.insert("end", current_text + current_line[:char_idx + 1] + "|")
        result_text.configure(state="disabled")
        root.after(30, lambda: animate_typing(display_text, stage=1, line_idx=line_idx, char_idx=char_idx + 1, current_text=current_text))
    else:
        current_text += current_line + "\n"
        result_text.configure(state="normal")
        result_text.delete("0.0", "end")
        result_text.insert("end", current_text + "|")
        result_text.configure(state="disabled")
        root.after(100, lambda: animate_typing(display_text, stage=1, line_idx=line_idx + 1, char_idx=0, current_text=current_text))

# --------------- Analyze Button Below Main Window --------------- #
def get_analyze_button_width():
    window_width = root.winfo_width()
    return min(int(window_width * 0.8), 400)

check_btn = ctk.CTkButton(root, text="Analyze Password", font=FONT_BUTTON, width=get_analyze_button_width(), height=40, corner_radius=10, 
                          fg_color=BUTTON_COLOR, command=check_password)
check_btn.pack(pady=15)
Tooltip(check_btn, "Analyze the password strength and breach status (Ctrl+A)")

# Update button width on window resize
def update_button_width(event):
    check_btn.configure(width=get_analyze_button_width())

root.bind("<Configure>", update_button_width)

# Keyboard Shortcuts
root.bind('<Control-c>', lambda event: copy_password())
root.bind('<Control-g>', lambda event: insert_password())
root.bind('<Control-a>', lambda event: check_password())

root.mainloop()