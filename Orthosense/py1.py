import tkinter as tk
from tkinter import ttk, messagebox
import serial
import threading
import time
import random

# ============================================================
# SETTINGS
# ============================================================

SERIAL_PORT = "COM5"       # CHANGE THIS
BAUD_RATE = 115200

# ============================================================
# SERIAL CONNECTION
# ============================================================

ser = None
serial_running = False

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    serial_running = True
except Exception as e:
    print("Serial connection unavailable:", e)
    print("The application will run in DEMO MODE.")


# ============================================================
# MAIN WINDOW
# ============================================================

root = tk.Tk()
root.title("OsteoCare • Smart OA Screening")
root.geometry("1200x750")
root.minsize(1000, 650)
root.configure(bg="#F5F7FA")


# ============================================================
# COLORS
# ============================================================

NAVY = "#172B4D"
BLUE = "#2563EB"
LIGHT_BLUE = "#E8F0FE"
GREEN = "#16A34A"
LIGHT_GREEN = "#DCFCE7"
ORANGE = "#EA580C"
LIGHT_ORANGE = "#FFEDD5"
RED = "#DC2626"
LIGHT_RED = "#FEE2E2"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
GRAY = "#64748B"
LIGHT_GRAY = "#E2E8F0"


# ============================================================
# VARIABLES
# ============================================================

patient_name = tk.StringVar()
patient_age = tk.StringVar()
patient_id = tk.StringVar()

pain = tk.IntVar(value=0)
stiffness = tk.IntVar(value=0)
mobility = tk.IntVar(value=0)
injury = tk.IntVar(value=0)

acc_x = tk.StringVar(value="0")
acc_y = tk.StringVar(value="0")
acc_z = tk.StringVar(value="0")

test_running = False
test_values = []


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


def make_button(parent, text, command, bg=BLUE):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=("Arial", 11, "bold"),
        bg=bg,
        fg="white",
        activebackground=bg,
        activeforeground="white",
        relief="flat",
        bd=0,
        padx=20,
        pady=12,
        cursor="hand2"
    )


def title(parent, text, subtitle=None):
    tk.Label(
        parent,
        text=text,
        font=("Arial", 24, "bold"),
        bg=WHITE,
        fg=NAVY
    ).pack(anchor="w", padx=30, pady=(25, 5))

    if subtitle:
        tk.Label(
            parent,
            text=subtitle,
            font=("Arial", 11),
            bg=WHITE,
            fg=GRAY
        ).pack(anchor="w", padx=30, pady=(0, 20))


# ============================================================
# DASHBOARD
# ============================================================

def dashboard():

    clear_content()

    title(
        content,
        "Good morning, Healthcare Worker",
        "Smart Osteoarthritis Risk-Marker Screening"
    )

    cards = tk.Frame(content, bg=WHITE)
    cards.pack(fill="x", padx=30, pady=10)

    create_stat_card(cards, "Patients Screened", "127", BLUE)
    create_stat_card(cards, "Elevated Markers", "18", ORANGE)
    create_stat_card(cards, "Referrals", "11", RED)
    create_stat_card(cards, "Device Status", "● ONLINE", GREEN)

    tk.Label(
        content,
        text="Screening workflow",
        font=("Arial", 18, "bold"),
        bg=WHITE,
        fg=NAVY
    ).pack(anchor="w", padx=30, pady=(35, 15))

    workflow = tk.Frame(content, bg=WHITE)
    workflow.pack(fill="x", padx=30)

    steps = [
        ("01", "Patient", "Register patient"),
        ("02", "Questionnaire", "Collect symptoms"),
        ("03", "Movement", "Measure mobility"),
        ("04", "Assessment", "Generate report")
    ]

    for number, heading, desc in steps:

        box = tk.Frame(
            workflow,
            bg="#F8FAFC",
            highlightbackground=LIGHT_GRAY,
            highlightthickness=1
        )
        box.pack(side="left", expand=True, fill="both", padx=6)

        tk.Label(
            box,
            text=number,
            font=("Arial", 18, "bold"),
            fg=BLUE,
            bg="#F8FAFC"
        ).pack(pady=(20, 5))

        tk.Label(
            box,
            text=heading,
            font=("Arial", 13, "bold"),
            fg=TEXT,
            bg="#F8FAFC"
        ).pack()

        tk.Label(
            box,
            text=desc,
            font=("Arial", 10),
            fg=GRAY,
            bg="#F8FAFC"
        ).pack(pady=(5, 20))

    make_button(
        content,
        "＋  Start New Screening",
        patient_screen
    ).pack(anchor="e", padx=30, pady=35)


def create_stat_card(parent, heading, value, color):

    card = tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground=LIGHT_GRAY,
        highlightthickness=1
    )

    card.pack(side="left", expand=True, fill="both", padx=6)

    tk.Label(
        card,
        text=heading,
        font=("Arial", 10),
        fg=GRAY,
        bg=WHITE
    ).pack(anchor="w", padx=20, pady=(18, 5))

    tk.Label(
        card,
        text=value,
        font=("Arial", 20, "bold"),
        fg=color,
        bg=WHITE
    ).pack(anchor="w", padx=20, pady=(0, 18))


# ============================================================
# PATIENT SCREEN
# ============================================================

def patient_screen():

    clear_content()

    title(
        content,
        "New Patient",
        "Enter basic information before beginning the screening."
    )

    form = tk.Frame(content, bg=WHITE)
    form.pack(padx=60, pady=20, fill="x")

    fields = [
        ("Patient ID", patient_id),
        ("Full Name", patient_name),
        ("Age", patient_age)
    ]

    for label, variable in fields:

        tk.Label(
            form,
            text=label,
            font=("Arial", 11, "bold"),
            bg=WHITE,
            fg=TEXT
        ).pack(anchor="w", pady=(12, 5))

        tk.Entry(
            form,
            textvariable=variable,
            font=("Arial", 12),
            relief="solid",
            bd=1
        ).pack(fill="x", ipady=8)

    make_button(
        content,
        "Continue →",
        questionnaire
    ).pack(anchor="e", padx=60, pady=30)


# ============================================================
# QUESTIONNAIRE
# ============================================================

def questionnaire():

    clear_content()

    title(
        content,
        "Patient Questionnaire",
        "These questions help identify OA-associated symptoms and functional limitations."
    )

    questions = [
        ("How severe is your knee pain today?", pain),
        ("How much stiffness do you experience?", stiffness),
        ("How difficult is walking / climbing stairs?", mobility),
        ("Have you had a previous knee injury?", injury)
    ]

    frame = tk.Frame(content, bg=WHITE)
    frame.pack(fill="both", expand=True, padx=50)

    for question, variable in questions:

        box = tk.Frame(
            frame,
            bg="#F8FAFC",
            highlightbackground=LIGHT_GRAY,
            highlightthickness=1
        )
        box.pack(fill="x", pady=7)

        tk.Label(
            box,
            text=question,
            font=("Arial", 11, "bold"),
            bg="#F8FAFC",
            fg=TEXT
        ).pack(anchor="w", padx=20, pady=(12, 5))

        scale = tk.Scale(
            box,
            from_=0,
            to=4,
            orient="horizontal",
            variable=variable,
            length=400,
            bg="#F8FAFC",
            highlightthickness=0
        )
        scale.pack(anchor="w", padx=15, pady=(0, 10))

    make_button(
        content,
        "Continue to Movement Test →",
        movement_screen
    ).pack(anchor="e", padx=50, pady=25)


# ============================================================
# MOVEMENT SCREEN
# ============================================================

def movement_screen():

    clear_content()

    title(
        content,
        "Movement Assessment",
        "Connect the wearable sensor and perform the instructed movement."
    )

    status = tk.Frame(content, bg="#F8FAFC")
    status.pack(fill="x", padx=50, pady=15)

    tk.Label(
        status,
        text="●  MPU6050 SENSOR",
        font=("Arial", 13, "bold"),
        fg=GREEN if serial_running else ORANGE,
        bg="#F8FAFC"
    ).pack(anchor="w", padx=20, pady=15)

    readings = tk.Frame(content, bg=WHITE)
    readings.pack(fill="x", padx=50, pady=15)

    create_sensor_card(readings, "ACCELERATION X", acc_x)
    create_sensor_card(readings, "ACCELERATION Y", acc_y)
    create_sensor_card(readings, "ACCELERATION Z", acc_z)

    instruction = tk.Label(
        content,
        text="Sit on a chair → Stand up → Sit down\nRepeat 5 times",
        font=("Arial", 15, "bold"),
        bg=WHITE,
        fg=NAVY,
        justify="center"
    )
    instruction.pack(pady=35)

    global test_running

    test_running = False

    make_button(
        content,
        "▶  Start Movement Test",
        start_test
    ).pack(pady=10)

    make_button(
        content,
        "View Screening Result →",
        results,
        bg=GREEN
    ).pack(pady=10)

    update_sensor()


def create_sensor_card(parent, label, variable):

    card = tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground=LIGHT_GRAY,
        highlightthickness=1
    )

    card.pack(side="left", expand=True, fill="both", padx=6)

    tk.Label(
        card,
        text=label,
        font=("Arial", 9, "bold"),
        fg=GRAY,
        bg=WHITE
    ).pack(pady=(15, 5))

    tk.Label(
        card,
        textvariable=variable,
        font=("Arial", 20, "bold"),
        fg=BLUE,
        bg=WHITE
    ).pack(pady=(0, 15))


# ============================================================
# READ MPU6050
# ============================================================

def update_sensor():

    if ser and serial_running:

        try:

            line = ser.readline().decode(
                "utf-8",
                errors="ignore"
            ).strip()

            if line.startswith("X:"):

                parts = line.split("|")

                x = parts[0].replace("X:", "").strip()
                y = parts[1].replace("Y:", "").strip()
                z = parts[2].replace("Z:", "").strip()

                acc_x.set(x)
                acc_y.set(y)
                acc_z.set(z)

        except Exception:
            pass

    else:

        # DEMO MODE
        acc_x.set(str(random.randint(-1000, 1000)))
        acc_y.set(str(random.randint(-1000, 1000)))
        acc_z.set(str(random.randint(15000, 17000)))

    root.after(200, update_sensor)


# ============================================================
# MOVEMENT TEST
# ============================================================

def start_test():

    global test_running
    test_running = True

    test_values.clear()

    messagebox.showinfo(
        "Movement Test",
        "Test started!\n\nPerform 5 controlled sit-to-stand repetitions."
    )

    collect_movement()


def collect_movement():

    if not test_running:
        return

    try:
        value = abs(float(acc_x.get()))
        test_values.append(value)
    except:
        pass

    if len(test_values) < 50:
        root.after(200, collect_movement)


# ============================================================
# RESULTS
# ============================================================

def results():

    clear_content()

    title(
        content,
        "Screening Assessment",
        "AI-assisted interpretation of questionnaire and movement markers."
    )

    symptom_score = (
        pain.get() +
        stiffness.get() +
        mobility.get() +
        injury.get()
    )

    movement_score = 0

    if test_values:

        avg = sum(test_values) / len(test_values)

        if avg < 300:
            movement_score = 3
        elif avg < 700:
            movement_score = 2
        else:
            movement_score = 1

    total = symptom_score + movement_score

    if total >= 12:

        risk = "ELEVATED"
        color = RED
        bg = LIGHT_RED

        recommendation = (
            "Consider referral for clinical evaluation. "
            "Further assessment by a qualified healthcare professional "
            "is recommended."
        )

    elif total >= 7:

        risk = "MODERATE"
        color = ORANGE
        bg = LIGHT_ORANGE

        recommendation = (
            "Monitor symptoms and consider clinical evaluation "
            "if symptoms persist or worsen."
        )

    else:

        risk = "LOW"
        color = GREEN
        bg = LIGHT_GREEN

        recommendation = (
            "No major risk markers detected by this screening. "
            "Continue preventive mobility and healthy activity."
        )

    result_box = tk.Frame(
        content,
        bg=bg
    )
    result_box.pack(fill="x", padx=50, pady=20)

    tk.Label(
        result_box,
        text="SCREENING RESULT",
        font=("Arial", 11, "bold"),
        bg=bg,
        fg=GRAY
    ).pack(pady=(20, 5))

    tk.Label(
        result_box,
        text=risk,
        font=("Arial", 30, "bold"),
        bg=bg,
        fg=color
    ).pack(pady=(0, 20))

    details = tk.Frame(content, bg=WHITE)
    details.pack(fill="x", padx=50, pady=10)

    create_result_row(
        details,
        "Symptom markers",
        f"{symptom_score}/16"
    )

    create_result_row(
        details,
        "Movement assessment",
        "Completed"
    )

    create_result_row(
        details,
        "AI screening interpretation",
        "Generated"
    )

    tk.Label(
        content,
        text="AI-Assisted Summary",
        font=("Arial", 16, "bold"),
        bg=WHITE,
        fg=NAVY
    ).pack(anchor="w", padx=50, pady=(25, 5))

    summary = generate_summary(
        risk,
        pain.get(),
        stiffness.get(),
        mobility.get(),
        injury.get()
    )

    tk.Label(
        content,
        text=summary,
        font=("Arial", 11),
        bg="#F8FAFC",
        fg=TEXT,
        justify="left",
        wraplength=1000,
        padx=20,
        pady=20
    ).pack(fill="x", padx=50)

    make_button(
        content,
        "← New Screening",
        patient_screen
    ).pack(anchor="e", padx=50, pady=25)


def create_result_row(parent, label, value):

    row = tk.Frame(parent, bg=WHITE)
    row.pack(fill="x", pady=6)

    tk.Label(
        row,
        text=label,
        font=("Arial", 11),
        fg=GRAY,
        bg=WHITE
    ).pack(side="left")

    tk.Label(
        row,
        text=value,
        font=("Arial", 11, "bold"),
        fg=TEXT,
        bg=WHITE
    ).pack(side="right")


# ============================================================
# AI-STYLE SUMMARY
# ============================================================

def generate_summary(
    risk,
    pain_value,
    stiffness_value,
    mobility_value,
    injury_value
):

    observations = []

    if pain_value >= 3:
        observations.append(
            "reported knee pain is relatively high"
        )

    if stiffness_value >= 3:
        observations.append(
            "stiffness symptoms are notable"
        )

    if mobility_value >= 3:
        observations.append(
            "functional mobility difficulty is reported"
        )

    if injury_value >= 1:
        observations.append(
            "a previous knee injury is reported"
        )

    if not observations:
        observations.append(
            "no major symptom markers were reported"
        )

    observation_text = ", ".join(observations)

    return (
        f"The screening indicates a {risk.lower()} level of "
        f"OA-associated risk markers. The questionnaire suggests that "
        f"{observation_text}. Movement information from the wearable "
        f"assessment is considered alongside these reported symptoms. "
        f"{'Clinical evaluation is recommended.' if risk == 'ELEVATED' else 'The result should be interpreted as a screening indicator, not a diagnosis.'}"
    )


# ============================================================
# LEFT NAVIGATION
# ============================================================

sidebar = tk.Frame(
    root,
    bg=NAVY,
    width=230
)

sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(
    sidebar,
    text="OsteoCare",
    font=("Arial", 22, "bold"),
    fg=WHITE,
    bg=NAVY
).pack(pady=(35, 5))

tk.Label(
    sidebar,
    text="SMART OA SCREENING",
    font=("Arial", 8, "bold"),
    fg="#93C5FD",
    bg=NAVY
).pack(pady=(0, 35))


def nav_button(text, command):

    tk.Button(
        sidebar,
        text=text,
        command=command,
        font=("Arial", 11),
        anchor="w",
        bg=NAVY,
        fg=WHITE,
        activebackground="#27466F",
        activeforeground=WHITE,
        relief="flat",
        bd=0,
        padx=25,
        pady=14,
        cursor="hand2"
    ).pack(fill="x")


nav_button("▣   Dashboard", dashboard)
nav_button("＋   New Screening", patient_screen)
nav_button("◉   Movement Device", movement_screen)

tk.Label(
    sidebar,
    text="SYSTEM",
    font=("Arial", 8, "bold"),
    fg="#94A3B8",
    bg=NAVY
).pack(anchor="w", padx=25, pady=(35, 10))

tk.Label(
    sidebar,
    text="●  Device connected" if serial_running else "●  Demo mode",
    font=("Arial", 10),
    fg="#86EFAC" if serial_running else "#FDBA74",
    bg=NAVY
).pack(anchor="w", padx=25)


# ============================================================
# CONTENT AREA
# ============================================================

content = tk.Frame(
    root,
    bg=WHITE
)

content.pack(
    side="right",
    fill="both",
    expand=True
)


# ============================================================
# START
# ============================================================

dashboard()

root.mainloop()