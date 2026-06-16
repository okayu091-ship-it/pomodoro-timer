import tkinter as tk
import datetime
from tkinter import messagebox


WORK_MINUTES = 25
BREAK_MINUTES = 5
GRID_COLS = 8

root = tk.Tk()
root.title("ポモドーロタイマー")
root.geometry("500x600")
root.configure(bg="#2C2C2C")

# 状態管理
is_running = False
count_up_mode = False
count_up_active = False
elapsed_seconds = 0
is_work_mode = True
completed_pomodoros = 0
remaining_seconds = WORK_MINUTES * 60
timer_id = None

title_label = tk.Label(root, text="ポモドーロタイマー", font=("Arial", 20, "bold"), bg="#2C2C2C", fg="white")
title_label.pack(pady=20)

mode_display_label = tk.Label(root, text="モード：ルーティン", font=("Arial", 10), bg="#2C2C2C", fg="#AAAAAA")
mode_display_label.pack()

mode_label = tk.Label(root, text="勉強中", font=("Arial", 16), bg="#2C2C2C", fg="#FF6B6B")
mode_label.pack()

timer_label = tk.Label(root, text="25:00", font=("Arial", 60, "bold"), bg="#2C2C2C", fg="white")
timer_label.pack(pady=10)

btn_frame = tk.Frame(root, bg="#2C2C2C")
btn_frame.pack(pady=20)

start_btn = tk.Button(btn_frame, text="スタート", font=("Arial", 14), width=8, bg="#FF6B6B", fg="white", relief="flat")
start_btn.grid(row=0, column=0, padx=10)

reset_btn = tk.Button(btn_frame, text="リセット", font=("Arial", 14), width=8, bg="#555555", fg="white", relief="flat")
reset_btn.grid(row=0, column=1, padx=10)

settings_btn = tk.Button(btn_frame, text="設定", font=("Arial", 14), width=8, bg="#777777", fg="white", relief="flat")
settings_btn.grid(row=0, column=2, padx=10)

break_btn = tk.Button(btn_frame, text="休憩する", font=("Arial", 14), width=10, bg="#6BCB77", fg="white", relief="flat")
break_btn.grid(row=1, column=0, columnspan=3, pady=5)
break_btn.grid_remove()


total_label = tk.Label(root, text="累計: 0時間0分（0ポモドーロ）", font=("Arial", 12), bg="#2C2C2C", fg="#AAAAAA")
total_label.pack()

grid_frame = tk.Frame(root, bg="#2C2C2C")
grid_frame.pack(pady=20)

blocks = []
for i in range(40):
    block = tk.Label(grid_frame, text="  ", width=3, height=1, bg="#444444", relief="flat")
    row = i // GRID_COLS
    col = i % GRID_COLS
    block.grid(row=row, column=col, padx=3, pady=3)
    blocks.append(block)


def open_settings():
    settings_win = tk.Toplevel(root)
    settings_win.title("設定")
    settings_win.geometry("300x150")
    settings_win.configure(bg="#2C2C2C")

    tk.Label(settings_win, text="タイマーモード", font=("Arial", 14), bg="#2C2C2C", fg="white").pack(pady=10)

    def set_forced():
        global count_up_mode
        count_up_mode = False
        mode_display_label.config(text="モード：ルーティン")
        settings_win.destroy()

    def set_countup():
        global count_up_mode
        count_up_mode = True
        mode_display_label.config(text="モード：カウントアップ")
        settings_win.destroy()

    tk.Button(settings_win, text="ルーティンモード", font=("Arial", 12), bg="#FF6B6B", fg="white", relief="flat", command=set_forced).pack(pady=5)
    tk.Button(settings_win, text="カウントアップモード", font=("Arial", 12), bg="#4D96FF", fg="white", relief="flat", command=set_countup).pack(pady=5)



def save_record():
    today = datetime.date.today()
    total_minutes = completed_pomodoros * WORK_MINUTES
    with open("study_record.txt", "a", encoding="utf-8") as f:
        f.write(f"{today} : {total_minutes}分（{completed_pomodoros}ポモドーロ）\n")



def update_display():
    if count_up_active:
        mins, secs = divmod(elapsed_seconds, 60)
        timer_label.config(text=f"+{mins:02d}:{secs:02d}")
    else:
        mins, secs = divmod(remaining_seconds, 60)
        timer_label.config(text=f"{mins:02d}:{secs:02d}")
    total_minutes = completed_pomodoros * WORK_MINUTES
    hours = total_minutes // 60
    minutes = total_minutes % 60
    total_label.config(text=f"累計: {hours}時間{minutes}分（{completed_pomodoros}ポモドーロ）")


def update_blocks():
    for i, block in enumerate(blocks):
        if i < completed_pomodoros:
            block.config(bg="#FF6B6B")
        else:
            block.config(bg="#444444")


def switch_mode():
    global is_work_mode, remaining_seconds
    if is_work_mode:
        is_work_mode = False
        remaining_seconds = BREAK_MINUTES * 60
        mode_label.config(text="休憩中", fg="#6BCB77")
        timer_label.config(fg="#6BCB77")
    else:
        is_work_mode = True
        remaining_seconds = WORK_MINUTES * 60
        mode_label.config(text="勉強中", fg="#FF6B6B")
        timer_label.config(fg="white")
    update_display()


def tick():
    global remaining_seconds, elapsed_seconds, is_running, completed_pomodoros, timer_id, count_up_active
    if count_up_active:
        elapsed_seconds += 1
        update_display()
        timer_id = root.after(1000, tick)
    elif remaining_seconds > 0:
        remaining_seconds -= 1
        update_display()
        timer_id = root.after(1000, tick)
    else:
        # タイマー終了
        if is_work_mode:
            completed_pomodoros += 1
            update_blocks()
            root.bell()
            if count_up_mode:
                count_up_active = True
                elapsed_seconds = 0
                break_btn.grid(row=1, column=0, columnspan=3, pady=5)
                tick()
            else:
                switch_mode()
                tick()
        else:
            save_record()
            switch_mode()
            is_running = False
            start_btn.config(text="スタート")




def start_break():
    global count_up_active, elapsed_seconds, timer_id
    if timer_id:
        root.after_cancel(timer_id)
    count_up_active = False
    elapsed_seconds = 0
    break_btn.grid_remove()
    switch_mode()
    tick()


def toggle_start():
    global is_running, timer_id
    if is_running:
        is_running = False
        if timer_id:
            root.after_cancel(timer_id)
        start_btn.config(text="スタート")
    else:
        is_running = True
        start_btn.config(text="一時停止")
        tick()


def reset():
    global is_running, is_work_mode, remaining_seconds, timer_id
    if not messagebox.askyesno("確認", "本当にリセットしますか？"):
        return
    if timer_id:
        root.after_cancel(timer_id)
    is_running = False
    is_work_mode = True
    remaining_seconds = WORK_MINUTES * 60
    mode_label.config(text="勉強中", fg="#FF6B6B")
    timer_label.config(fg="white")
    start_btn.config(text="スタート")
    update_display()


start_btn.config(command=toggle_start)
reset_btn.config(command=reset)
settings_btn.config(command=open_settings)
break_btn.config(command=start_break)

update_display()
root.mainloop()
