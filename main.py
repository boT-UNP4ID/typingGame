from tkinter import *
import random
import time

WORD_BANKS = {
    "Normal": ["apple", "banana", "keyboard"],
    "Hard": ["binary search", "linked list", "cloud storage"],
    "Nightmare": ["Practice makes perfect.", "Accuracy is more important than speed."],
}

timer_id = None
n = 10
score = 0
total = 0
r = 0
current_difficulty = "Normal"
chars_typed = 0
start_time = None
current_text = ""
round_active = False


def set_difficulty(level):
    global current_difficulty
    current_difficulty = level
    lbl_diff.config(text=f"目前難度：{level}")


def countdown():
    global n, timer_id

    lbl2.config(text=str(n))
    if n == 0:
        time_up()
    else:
        n -= 1
        timer_id = root.after(1000, countdown)


def time_up():
    global total, round_active, timer_id

    if not round_active:
        return

    round_active = False

    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None

    ety.delete(0, END)
    txt_question.config(bg="#ffd6d6")
    lbl_result.config(text="太慢了！", fg="red")

    total += 1
    update_stats()

    root.after(180, lambda: txt_question.config(bg="#d9e8f5"))

    if total >= r:
        root.after(700, game_over)
    else:
        root.after(700, w)


def animate_flash(color):
    txt_question.config(bg=color)
    root.after(150, lambda: txt_question.config(bg="#d9e8f5"))


def display_text_colored(user_input=""):
    txt_question.config(state="normal")
    txt_question.delete("1.0", END)
    txt_question.insert("1.0", current_text)

    txt_question.tag_remove("correct", "1.0", END)
    txt_question.tag_remove("wrong", "1.0", END)
    txt_question.tag_remove("pending", "1.0", END)

    correct_len = 0

    for i in range(min(len(user_input), len(current_text))):
        if user_input[i] == current_text[i]:
            correct_len += 1
        else:
            break

    # 前面連續正確
    if correct_len > 0:
        txt_question.tag_add("correct", f"1.{0}", f"1.{correct_len}")

    # 第一個錯誤位置
    if len(user_input) > correct_len and correct_len < len(current_text):
        txt_question.tag_add("wrong", f"1.{correct_len}", f"1.{correct_len + 1}")

    # 剩下未完成部分
    start_pending = correct_len
    if len(user_input) > correct_len and correct_len < len(current_text):
        start_pending = correct_len + 1

    if start_pending < len(current_text):
        txt_question.tag_add("pending", f"1.{start_pending}", f"1.{len(current_text)}")

    txt_question.config(state="disabled")


def on_typing(event=None):
    if not round_active:
        return

    user_input = ety.get()
    display_text_colored(user_input)


def w():
    global n, timer_id, current_text, round_active

    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None

    n = 10
    round_active = True
    current_text = random.choice(WORD_BANKS[current_difficulty])

    lbl2.config(text=str(n))
    lbl_result.config(text="")
    ety.delete(0, END)
    display_text_colored("")
    countdown()


def calculate_wpm():
    if start_time is None:
        return 0

    elapsed = time.time() - start_time
    if elapsed <= 0:
        return 0

    return (chars_typed / 5) / (elapsed / 60)


def update_stats():
    wpm = calculate_wpm()
    accuracy = (score / total * 100) if total > 0 else 0

    lbl_score.config(text=f"你的成績(答對/全部)：{score}/{total}")
    lbl_wpm.config(text=f"WPM：{wpm:.2f}")
    lbl_acc.config(text=f"正確率：{accuracy:.1f}%")


def check(event=None):
    global score, total, timer_id, chars_typed, round_active

    if not round_active:
        return

    round_active = False

    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None

    ans = ety.get()

    if ans == current_text:
        score += 1
        chars_typed += len(ans)
        lbl_result.config(text="正確！", fg="green")
        animate_flash("#d8f5d0")
    else:
        lbl_result.config(text="錯誤！", fg="red")
        animate_flash("#ffd6d6")

    total += 1
    update_stats()

    if total >= r:
        root.after(500, game_over)
        return

    ety.delete(0, END)
    root.after(500, w)


def game_over():
    global timer_id, round_active
    round_active = False

    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None

    lbl_result.config(text="遊戲結束！", fg="blue")
    lbl2.config(text="0")
    ety.delete(0, END)
    btn.config(state="normal")
    display_text_colored("")


def start():
    global r, score, total, chars_typed, start_time

    try:
        r = int(ety.get())
        if r <= 0:
            lbl_result.config(text="請輸入大於 0 的回合數", fg="red")
            return
    except ValueError:
        lbl_result.config(text="請輸入回合數", fg="red")
        return

    score = 0
    total = 0
    chars_typed = 0
    start_time = time.time()

    lbl_score.config(text="你的成績(答對/全部)：0/0")
    lbl_wpm.config(text="WPM：0.00")
    lbl_acc.config(text="正確率：0.0%")
    lbl_result.config(text="", fg="black")

    ety.delete(0, END)
    btn.config(state="disabled")
    w()


def on_enter(event=None):
    if btn["state"] == "normal":
        start()
    else:
        check()


if __name__ == "__main__":
    root = Tk()
    root.title("Speed Typing Challenge")
    root.geometry("600x780")
    root.configure(bg="#f2f6fc")

    lbl_title = Label(
        root,
        text="Speed Typing Challenge",
        font=("標楷體", 28, "bold"),
        bg="#a4234c",
        fg="white",
        width=28,
        pady=10,
    )
    lbl_title.grid(row=0, column=0, columnspan=3, pady=15)

    btn_normal = Button(
        root,
        text="Normal",
        font=("標楷體", 18, "bold"),
        width=12,
        command=lambda: set_difficulty("Normal"),
    )
    btn_normal.grid(row=1, column=0, pady=10, padx=10)

    btn_hard = Button(
        root,
        text="Hard",
        font=("標楷體", 18, "bold"),
        width=12,
        command=lambda: set_difficulty("Hard"),
    )
    btn_hard.grid(row=1, column=1, pady=10, padx=10)

    btn_nightmare = Button(
        root,
        text="Nightmare",
        font=("標楷體", 18, "bold"),
        width=12,
        command=lambda: set_difficulty("Nightmare"),
    )
    btn_nightmare.grid(row=1, column=2, pady=10, padx=10)

    lbl_diff = Label(
        root,
        text="目前難度：Normal",
        font=("標楷體", 18, "bold"),
        bg="#f2f6fc",
    )
    lbl_diff.grid(row=2, column=0, columnspan=3, pady=10)

    lbl2 = Label(
        root,
        text=str(n),
        font=("標楷體", 28, "bold"),
        bg="#5c89b7",
        fg="white",
        width=8,
        height=1,
    )
    lbl2.grid(row=3, column=0, columnspan=3, pady=15)

    txt_question = Text(
        root,
        font=("Consolas", 24, "bold"),
        width=32,
        height=2,
        wrap="word",
        bg="#d9e8f5",
        relief="flat",
        bd=0,
    )
    txt_question.grid(row=4, column=0, columnspan=3, pady=15)
    txt_question.config(state="disabled")

    txt_question.tag_config("correct", foreground="green")
    txt_question.tag_config("wrong", foreground="red")
    txt_question.tag_config("pending", foreground="black")

    ety = Entry(root, font=("Consolas", 22), justify="center", width=25)
    ety.grid(row=5, column=0, columnspan=3, pady=10)
    ety.bind("<KeyRelease>", on_typing)
    ety.bind("<Return>", on_enter)

    btn = Button(
        root,
        text="Start",
        font=("標楷體", 22, "bold"),
        width=10,
        command=start,
        bg="#5c89b7",
        fg="white",
    )
    btn.grid(row=6, column=0, columnspan=3, pady=15)

    lbl_result = Label(
        root,
        text="請先輸入回合數後按 Start",
        font=("標楷體", 20, "bold"),
        bg="#f2f6fc",
        fg="black",
    )
    lbl_result.grid(row=7, column=0, columnspan=3, pady=8)

    lbl_score = Label(
        root,
        text="你的成績(答對/全部)：0/0",
        font=("標楷體", 20, "bold"),
        fg="red",
        bg="#f2f6fc",
    )
    lbl_score.grid(row=8, column=0, columnspan=3, pady=8)

    lbl_wpm = Label(
        root,
        text="WPM：0.00",
        font=("標楷體", 20, "bold"),
        fg="blue",
        bg="#f2f6fc",
    )
    lbl_wpm.grid(row=9, column=0, columnspan=3, pady=8)

    lbl_acc = Label(
        root,
        text="正確率：0.0%",
        font=("標楷體", 20, "bold"),
        fg="#8a2be2",
        bg="#f2f6fc",
    )
    lbl_acc.grid(row=10, column=0, columnspan=3, pady=8)

    root.mainloop()
