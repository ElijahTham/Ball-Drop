import tkinter as tk
import random

root = tk.Tk()
root.title("Ball Drop")

W, H = 400, 500
canvas = tk.Canvas(root, width=W, height=H, bg='black')
canvas.pack()

BASE_SPEED = 3
INITIAL_PAD_W = 80
ball_r = 10

score = 0
high_score = 0
lives = 3
game_over = False

pad_w = INITIAL_PAD_W
pad_x = W // 2
pad_y = H - 30

balls = []
powerups = []


def create_ball(color="red", x=200, y=50, dx=3, dy=3):
    ball_id = canvas.create_oval(0, 0, 0, 0, fill=color, outline="white")
    return {"id": ball_id, "x": x, "y": y, "dx": dx, "dy": dy}


def create_powerup():
    px = random.randint(20, W - 20)
    p_type = random.choice(["big", "small"])
    color = "green" if p_type == "big" else "red"
    p_id = canvas.create_rectangle(px - 10, -20, px + 10, 0, fill=color, outline="white")
    return {"id": p_id, "x": px, "y": -10, "speed": 2, "type": p_type}

balls.append(create_ball("red"))

score_label = tk.Label(root, text=f'Score: {score} | Best: {high_score} | Lives: {lives}',
                       font=('Arial', 12, 'bold'), bg="white")
score_label.pack(pady=5)

paddle = canvas.create_rectangle(0, 0, 0, 0, fill="cyan", outline="white")

def move_left(event):
    global pad_x
    if not game_over:
        pad_x = max(pad_w // 2, pad_x - 25)
        update_paddle()


def move_right(event):
    global pad_x
    if not game_over:
        pad_x = min(W - pad_w // 2, pad_x + 25)
        update_paddle()


def update_paddle():
    canvas.coords(paddle, pad_x - pad_w // 2, pad_y - 7, pad_x + pad_w // 2, pad_y + 7)


def restart_game():
    global score, lives, game_over, pad_w, balls, powerups, paddle, pad_x
    score = 0
    lives = 3
    game_over = False
    pad_w = INITIAL_PAD_W
    pad_x = W // 2

    canvas.delete("all")
    balls = [create_ball("red")]
    powerups = []
    paddle = canvas.create_rectangle(0, 0, 0, 0, fill="cyan", outline="white")

    score_label.config(text=f'Score: {score} | Best: {high_score} | Lives: {lives}')
    update_paddle()
    game_loop()


def game_loop():
    global score, lives, game_over, pad_w, high_score

    if game_over:
        eturn

    if score >= 5 and random.random() < 0.007 and len(powerups) < 2:
        powerups.append(create_powerup())

    for p in powerups[:]:
        p["y"] += p["speed"]
        canvas.coords(p["id"], p["x"] - 10, p["y"] - 10, p["x"] + 10, p["y"] + 10)

        if (p["y"] + 10 >= pad_y - 7 and p["y"] - 10 <= pad_y + 7 and
                pad_x - pad_w // 2 <= p["x"] <= pad_x + pad_w // 2):
            if p["type"] == "big":
                pad_w = min(150, pad_w + 30)
            else:
                pad_w = max(30, pad_w - 20)
            update_paddle()
            canvas.delete(p["id"])
            powerups.remove(p)
        elif p["y"] > H:
            canvas.delete(p["id"])
            powerups.remove(p)

    if score >= 10 and len(balls) == 1:
        balls.append(create_ball("orange", x=W // 2, y=50, dx=-BASE_SPEED, dy=BASE_SPEED))

    for b in balls:
        b["x"] += b["dx"]
        b["y"] += b["dy"]

        if b["x"] - ball_r <= 0 or b["x"] + ball_r >= W: b["dx"] *= -1
        if b["y"] - ball_r <= 0: b["dy"] = abs(b["dy"])

        if (b["y"] + ball_r >= pad_y - 7 and b["y"] + ball_r <= pad_y + 7 and
                pad_x - pad_w // 2 <= b["x"] <= pad_x + pad_w // 2):

            hit_pos = (b["x"] - pad_x) / (pad_w / 2)
            b["dx"] = hit_pos * 5
            b["dy"] = -abs(b["dy"])

            score += 1

            if score > high_score:
                high_score = score

            score_label.config(text=f'Score: {score} | Best: {high_score} | Lives: {lives}')
            canvas.itemconfig(b["id"], fill=random.choice(['red', 'yellow', 'green', 'blue', 'orange']))

            if score % 5 == 0:
                for ball_obj in balls:
                    ball_obj["dx"] *= 1.05
                    ball_obj["dy"] *= 1.05
                if pad_w > 40:
                    pad_w -= 10
                    update_paddle()

        canvas.coords(b["id"], b["x"] - ball_r, b["y"] - ball_r, b["x"] + ball_r, b["y"] + ball_r)

        if b["y"] + ball_r >= H:
            lives -= 1
            score_label.config(text=f'Score: {score} | Best: {high_score} | Lives: {lives}')
            if lives > 0:
                for rb in balls:
                    rb["x"], rb["y"] = W // 2, 50
                    rb["dy"] = abs(rb["dy"])
                root.after(600, game_loop)
                return
            else:
                game_over = True
                canvas.create_text(W // 2, H // 2, text=f"GAME OVER\nFinal Score: {score}",
                                   fill="white", font=("Arial", 28, "bold"), justify="center")
                return

    root.after(15, game_loop)

root.bind('<Left>', move_left)
root.bind('<Right>', move_right)
tk.Button(root, text="Restart", command=restart_game, font=("Arial", 10, "bold")).pack(pady=5)

update_paddle()
game_loop()
root.mainloop()