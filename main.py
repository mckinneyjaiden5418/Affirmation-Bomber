"""Affirmation bomber."""

import random
import threading
import time
import tkinter as tk
from typing import Final


# Settings
# --------
SPAWN_DELAY: Final[float] = 0.01
WINDOW_WIDTH: Final[int] = 320
WINDOW_HEIGHT: Final[int] = 160
STOP_PHRASE: Final[str] = "I love myself"
# --------

AFFIRMATIONS: Final[list[str]] = [
    "You are valuable. 💛",
    "You can be loved. 🤍",
    "You are enough. ✨",
    "You are worthy of happiness. 🌸",
    "You matter to the world. 🌍",
    "You are stronger than you know. 💪",
    "You deserve kindness. 🕊️",
    "You are capable of great things. 🚀",
    "You are not alone. 🤝",
    "You bring light to others. ☀️",
    "You are growing every day. 🌱",
    "You are seen and heard. 👁️",
    "You have purpose. 🎯",
    "You are resilient. 🔥",
    "You are beautiful inside and out. 🌺",
    "Good things are coming your way. 🌈",
    "You are doing your best. 🏅",
    "You are brave. 🦁",
    "You are worthy of love. 💖",
    "Today, choose yourself. 🌟",
]

PALETTES: Final[list[dict[str, str]]] = [
    {"bg": "#1a1a2e", "fg": "#e2b96f", "accent": "#e2b96f"},
    {"bg": "#0d2137", "fg": "#7ecfff", "accent": "#7ecfff"},
    {"bg": "#1e0a2e", "fg": "#d4a4ff", "accent": "#d4a4ff"},
    {"bg": "#0a2e1e", "fg": "#6fffd4", "accent": "#6fffd4"},
    {"bg": "#2e0a0a", "fg": "#ff9a9a", "accent": "#ff9a9a"},
    {"bg": "#2e2a0a", "fg": "#ffe96f", "accent": "#ffe96f"},
    {"bg": "#ffffff", "fg": "#1a1a2e", "accent": "#e2b96f"},
    {"bg": "#fdf0f8", "fg": "#4a1a4a", "accent": "#c96fc9"},
]

running: bool = True
windows: list[tk.Toplevel] = []
root: tk.Tk | None = None


def get_screen_size() -> tuple[int, int]:
    """Get the screen width and height.

    Returns:
        tuple[int, int]: Screen width and height in pixels.
    """
    tmp: tk.Tk = tk.Tk()
    tmp.withdraw()
    width: int = tmp.winfo_screenwidth()
    height: int = tmp.winfo_screenheight()
    tmp.destroy()
    return width, height


def fade_in(win: tk.Toplevel, alpha: float = 0.0) -> None:
    """Recursively fade a window in by incrementing its alpha.

    Args:
        win (tk.Toplevel): The window to fade in.
        alpha (float): Current alpha value (0.0 to 0.93).
    """
    if not win.winfo_exists():
        return
    alpha = min(alpha + 0.07, 0.93)
    win.attributes("-alpha", alpha)
    if alpha < 0.93:
        win.after(20, lambda: fade_in(win, alpha))


def make_affirmation_window(screen_w: int, screen_h: int) -> None:
    """Spawn a single styled affirmation popup at a random screen position.

    Args:
        screen_w (int): Screen width in pixels.
        screen_h (int): Screen height in pixels.
    """
    win: tk.Toplevel = tk.Toplevel(root)
    win.overrideredirect(True)
    win.attributes("-topmost", True)
    win.attributes("-alpha", 0.0)

    pal: dict[str, str] = random.choice(PALETTES)
    msg: str = random.choice(AFFIRMATIONS)

    x: int = random.randint(0, max(0, screen_w - WINDOW_WIDTH))
    y: int = random.randint(0, max(0, screen_h - WINDOW_HEIGHT))
    win.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")

    outer: tk.Frame = tk.Frame(win, bg=pal["accent"], padx=3, pady=3)
    outer.pack(fill="both", expand=True)

    inner: tk.Frame = tk.Frame(outer, bg=pal["bg"])
    inner.pack(fill="both", expand=True)

    bar: tk.Frame = tk.Frame(inner, bg=pal["accent"], height=24)
    bar.pack(fill="x")
    bar.pack_propagate(False)

    tk.Label(
        bar,
        text="✦ affirmation ✦",
        bg=pal["accent"],
        fg=pal["bg"],
        font=("Courier", 9, "bold"),
    ).pack(side="left", padx=6)

    lbl: tk.Label = tk.Label(
        inner,
        text=msg,
        bg=pal["bg"],
        fg=pal["fg"],
        font=("Georgia", 13, "italic"),
        wraplength=WINDOW_WIDTH - 30,
        justify="center",
        padx=10,
        pady=10,
    )
    lbl.pack(expand=True, fill="both")

    def start_drag(e: tk.Event) -> None:
        """Record drag start position.

        Args:
            e (tk.Event): Mouse event.
        """
        win._dx = e.x
        win._dy = e.y

    def do_drag(e: tk.Event) -> None:
        """Move window while dragging.

        Args:
            e (tk.Event): Mouse event.
        """
        nx: int = win.winfo_x() + e.x - win._dx
        ny: int = win.winfo_y() + e.y - win._dy
        win.geometry(f"+{nx}+{ny}")

    for widget in (inner, lbl):
        widget.bind("<ButtonPress-1>", start_drag)
        widget.bind("<B1-Motion>", do_drag)

    fade_in(win)
    windows.append(win)


def spawn_loop(screen_w: int, screen_h: int) -> None:
    """Continuously spawn affirmation windows until stopped.

    Args:
        screen_w (int): Screen width in pixels.
        screen_h (int): Screen height in pixels.
    """
    global running
    while running:
        try:
            root.after(0, make_affirmation_window, screen_w, screen_h)
        except Exception:
            break
        time.sleep(SPAWN_DELAY)


def stop_all() -> None:
    """Destroy all open affirmation windows and exit the application."""
    global running
    running = False
    for win in windows:
        try:
            win.destroy()
        except Exception:
            pass
    root.after(100, root.destroy)


def show_stop_prompt(screen_w: int, screen_h: int) -> None:
    """Show the stop prompt dialog requiring the user to type the stop phrase.

    Args:
        screen_w (int): Screen width in pixels.
        screen_h (int): Screen height in pixels.
    """
    prompt: tk.Toplevel = tk.Toplevel(root)
    prompt.title("Are you sure?")
    prompt.attributes("-topmost", True)
    prompt.resizable(False, False)
    prompt.geometry(f"380x220+{screen_w // 2 - 190}+{screen_h // 2 - 110}")
    prompt.configure(bg="#1a1a2e")
    prompt.protocol("WM_DELETE_WINDOW", lambda: None)

    tk.Label(
        prompt,
        text="Want to stop?",
        bg="#1a1a2e",
        fg="#e2b96f",
        font=("Georgia", 15, "bold"),
    ).pack(pady=(22, 4))

    tk.Label(
        prompt,
        text=f'Type  "{STOP_PHRASE}"  to exit',
        bg="#1a1a2e",
        fg="#aaa",
        font=("Courier", 10),
    ).pack(pady=(0, 12))

    entry_var: tk.StringVar = tk.StringVar()
    feedback_var: tk.StringVar = tk.StringVar()

    entry: tk.Entry = tk.Entry(
        prompt,
        textvariable=entry_var,
        font=("Georgia", 12),
        justify="center",
        bg="#0d0d1f",
        fg="#ffffff",
        insertbackground="#e2b96f",
        relief="flat",
        bd=6,
        width=24,
    )
    entry.pack(ipady=6)
    entry.focus()

    feedback: tk.Label = tk.Label(
        prompt,
        textvariable=feedback_var,
        bg="#1a1a2e",
        fg="#ff7070",
        font=("Courier", 9),
    )
    feedback.pack(pady=6)

    def check_phrase(event: tk.Event | None = None) -> None:
        """Validate the typed phrase and stop the bomber if correct.

        Args:
            event (tk.Event | None): Key event, if triggered by a keypress.
        """
        typed: str = entry_var.get()
        if typed == STOP_PHRASE:
            prompt.destroy()
            stop_all()
        else:
            feedback_var.set("Not quite — mean it! 💛")
            entry.config(bg="#2e0a0a")
            entry_var.set("")
            entry.after(600, lambda: entry.config(bg="#0d0d1f"))

    def cancel(event: tk.Event | None = None) -> None:
        """Close the stop prompt without stopping the bomber.

        Args:
            event (tk.Event | None): Key event, if triggered by a keypress.
        """
        prompt.destroy()

    entry.bind("<Return>", check_phrase)
    entry.bind("<Escape>", cancel)

    btn_frame: tk.Frame = tk.Frame(prompt, bg="#1a1a2e")
    btn_frame.pack(pady=4)

    tk.Button(
        btn_frame,
        text="✓  Confirm",
        command=check_phrase,
        bg="#e2b96f",
        fg="#1a1a2e",
        font=("Courier", 9, "bold"),
        relief="flat",
        padx=10,
        pady=4,
        cursor="hand2",
    ).pack(side="left", padx=6)

    tk.Button(
        btn_frame,
        text="✕  Cancel",
        command=cancel,
        bg="#333",
        fg="#aaa",
        font=("Courier", 9),
        relief="flat",
        padx=10,
        pady=4,
        cursor="hand2",
    ).pack(side="left", padx=6)


def main() -> None:
    """Entry point — builds the HUD and starts the spawn loop."""
    global root

    screen_w: int
    screen_h: int
    screen_w, screen_h = get_screen_size()

    root = tk.Tk()
    root.withdraw()

    hud: tk.Toplevel = tk.Toplevel(root)
    hud.title("Affirmation Bomber")
    hud.attributes("-topmost", True)
    hud.resizable(False, False)
    hud.geometry(f"300x90+{screen_w // 2 - 150}+20")
    hud.configure(bg="#1a1a2e")
    hud.protocol("WM_DELETE_WINDOW", lambda: show_stop_prompt(screen_w, screen_h))

    tk.Label(
        hud,
        text="💛 Affirmation Bomber Running",
        bg="#1a1a2e",
        fg="#e2b96f",
        font=("Georgia", 12, "bold"),
    ).pack(pady=(14, 2))

    tk.Label(
        hud,
        text=f'Click Stop and type "{STOP_PHRASE}"',
        bg="#1a1a2e",
        fg="#888",
        font=("Courier", 8),
    ).pack()

    tk.Button(
        hud,
        text="Stop",
        command=lambda: show_stop_prompt(screen_w, screen_h),
        bg="#e2b96f",
        fg="#1a1a2e",
        font=("Courier", 9, "bold"),
        relief="flat",
        padx=10,
        pady=4,
        cursor="hand2",
    ).pack(pady=8)

    spawn_thread: threading.Thread = threading.Thread(
        target=spawn_loop,
        args=(screen_w, screen_h),
        daemon=True,
    )
    spawn_thread.start()

    root.mainloop()


if __name__ == "__main__":
    main()