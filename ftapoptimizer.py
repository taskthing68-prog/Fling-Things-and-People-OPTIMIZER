#!/usr/bin/env python3
import threading
import time
import subprocess
import os
import signal
from pynput import mouse, keyboard
from pynput.mouse import Controller as MouseController, Button
from pynput.keyboard import Key, Listener

BANNER = [
"  _____ _____  _    ____     ___        _   _           _              ",
" |  ___|_   _|/ \\  |  _ \\   / _ \\ _ __ | |_(_)_ __ ___ (_)_______ _ __ ",
" | |_    | | / _ \\ | |_) | | | | | '_ \\| __| | '_ ` _ \\| |_  / _ \\ '__|",
" |  _|   | |/ ___ \\|  __/  | |_| | |_) | |_| | | | | | | |/ /  __/ |   ",
" |_|     |_/_/   \\_\\_|      \\___/| .__/ \\__|_|_| |_| |_|_/___\\___|_|   ",
"                                 |_|                                   ",
"",
"!!! ALSO WORKS ON FLING THIS AND THAT AND OTHER FLING GAMES!!!",
"------------------------------------------------",
"CONTROLS:",
"X = Mouse Wheel Slides Forward at Maximum Limit",
"Z = Mouse Wheel Slides BACKWARD at Maximum Limit",
"V = Autoclicker",
"N = Double Click + Hold Toggle",
"- = Tab, doesnt work",
"F2 = PAUSE/UNPAUSE THIS SCRIPT (stops all auto functions)",
"F8 = Exit/Close Permanently",
"--------------------------------------------------",
"GUIDE",
"---------------------------------------------------",
"CREDITS:",
"Made by Silever",
"Discord: tssthegoofyperson",
"----------------------------------------------------"
]

def rgb(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def gradient(line):
    c1 = (0, 255, 255)
    c2 = (160, 0, 255)
    out = ""
    n = len(line)
    for i, ch in enumerate(line):
        t = i / max(n - 1, 1)
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        out += rgb(r, g, b) + ch
    return out + "\033[0m"

def print_banner():
    for line in BANNER:
        print(gradient(line))

mouse_controller = MouseController()

scroll_multiplier = 120
increase_key = 'x'
decrease_key = 'z'
flick_key = 'v'
hold_key = 'n'
freeze_key = '-'
pause_key = Key.f2
exit_key = Key.f8

scrolling_forward = False
scrolling_backward = False
running = True
autoclicking = False
holding = False
is_frozen = False
script_paused = False

def find_sober_pids():
    pids = []
    try:
        result = subprocess.run(['pgrep', '-f', 'bwrap.*sober'], capture_output=True, text=True)
        for pid in result.stdout.strip().split():
            if pid:
                pids.append(int(pid))
    except:
        pass

    try:
        result = subprocess.run(['pgrep', '-f', 'sober'], capture_output=True, text=True)
        for pid in result.stdout.strip().split():
            if pid:
                pids.append(int(pid))
    except:
        pass

    try:
        result = subprocess.run(['pgrep', '-f', 'sober_services'], capture_output=True, text=True)
        for pid in result.stdout.strip().split():
            if pid:
                pids.append(int(pid))
    except:
        pass

    return list(set(pids))

def toggle_sober_freeze():
    global is_frozen

    if script_paused:
        print("\n[FREEZE] Script is paused! Press F2 to unpause first.")
        return

    pids = find_sober_pids()

    if not pids:
        print("\n[FREEZE] ERROR: No Sober processes found! Is Sober running?")
        return

    if not is_frozen:
        print(f"\n[FREEZE]  FREEZING Sober client... (press '-' again to unfreeze)")
        for pid in pids:
            try:
                os.kill(pid, signal.SIGSTOP)
            except:
                pass
        is_frozen = True
    else:
        print("\n[FREEZE]  UNFREEZING Sober client...")
        for pid in pids:
            try:
                os.kill(pid, signal.SIGCONT)
            except:
                pass
        is_frozen = False

def scroll_control():
    global scrolling_forward, scrolling_backward
    while running:
        if not script_paused:
            if scrolling_forward:
                mouse_controller.scroll(0, scroll_multiplier)
            if scrolling_backward:
                mouse_controller.scroll(0, -scroll_multiplier)
        time.sleep(0.05)

def auto_click():
    global autoclicking
    while autoclicking and running:
        if not script_paused:
            mouse_controller.click(Button.left, 1)
        time.sleep(0.01)

def double_click_hold():
    global holding
    if not script_paused:
        mouse_controller.click(Button.left, 1)
        time.sleep(0.05)
        mouse_controller.click(Button.left, 1)
        time.sleep(0.02)
        mouse_controller.press(Button.left)
        holding = True

def release_hold():
    global holding
    if holding:
        mouse_controller.release(Button.left)
        holding = False

def on_press(key):
    global scrolling_forward, scrolling_backward, running, autoclicking, holding, script_paused

    try:
        if key == pause_key:
            script_paused = not script_paused
            if script_paused:
                print("\n[SCRIPT] ⏸ PAUSED - All auto functions stopped. Press F2 again to resume.")
                release_hold()
            else:
                print("\n[SCRIPT] ▶ RESUME - Auto functions active again.")
            return

        if hasattr(key, 'char') and key.char is not None:

            if script_paused:
                return

            if key.char == increase_key:
                scrolling_forward = True
                print("\n[SCROLL] FORWARD ON")

            elif key.char == decrease_key:
                scrolling_backward = True
                print("\n[SCROLL] BACKWARD ON")

            elif key.char == flick_key:
                autoclicking = not autoclicking
                if autoclicking:
                    print("\n[CLICKER] Autoclicker ON")
                    threading.Thread(target=auto_click, daemon=True).start()
                else:
                    print("\n[CLICKER] Autoclicker OFF")

            elif key.char == hold_key:
                if not holding:
                    print("\n[HOLD] Double click + hold ON")
                    threading.Thread(target=double_click_hold, daemon=True).start()
                else:
                    print("\n[HOLD] OFF")
                    release_hold()

            elif key.char == freeze_key:
                print("\n[FREEZE] Key pressed!")
                threading.Thread(target=toggle_sober_freeze, daemon=True).start()

        elif key == exit_key:
            print("\n[EXIT] Shutting down...")
            running = False
            autoclicking = False
            release_hold()

            if is_frozen:
                print("[EXIT] Unfreezing Sober...")
                pids = find_sober_pids()
                for pid in pids:
                    try:
                        os.kill(pid, signal.SIGCONT)
                    except:
                        pass

            return False

    except Exception as e:
        print(f"\n[ERROR] {e}")

def on_release(key):
    global scrolling_forward, scrolling_backward

    if script_paused:
        return

    try:
        if hasattr(key, 'char') and key.char is not None:
            if key.char == increase_key:
                scrolling_forward = False
                print("\n[SCROLL] FORWARD OFF")

            elif key.char == decrease_key:
                scrolling_backward = False
                print("\n[SCROLL] BACKWARD OFF")
    except:
        pass

if __name__ == "__main__":
    print_banner()

    print("\n[INIT] Checking for Sober client...")
    pids = find_sober_pids()
    if pids:
        print(f"[INIT]  Found Sober processes: {pids}")
        print("[INIT] Press '-' to FREEZE Sober")
    else:
        print("[INIT]  WARNING: No Sober processes found!")
        print("[INIT] Start Sober first, then run this script.")

    print("\n" + "="*50)
    print("="*50)

    scroll_thread = threading.Thread(target=scroll_control, daemon=True)
    scroll_thread.start()

    with Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()

    print("[EXIT] Script terminated.")