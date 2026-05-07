import cv2
import home_page
import time
import subprocess, sys, os

def _is_hand_press(hands, x1, y1, x2, y2, dist_thresh=40):
    if not hands:
        return False
    hand = hands[0]
    lm = hand.get("lmList", None)
    if not lm or len(lm) < 13:
        return False
    ix, iy = lm[8][0], lm[8][1]
    tx, ty = lm[4][0], lm[4][1]
    if not (x1 < ix < x2 and y1 < iy < y2):
        return False
    dx = ix - tx; dy = iy - ty
    return (dx*dx + dy*dy) ** 0.5 < dist_thresh

def run_auth_frame(img, hands, state, detector):
    # ensure state keys
    if not isinstance(state, dict):
        state = {}
    state.setdefault("input", "")
    state.setdefault("pin", "1234")
    state.setdefault("msg", "")
    state.setdefault("last_time", 0)

    h, w = img.shape[:2]
    # Header
    cv2.rectangle(img, (0, 0), (w, 90), (30, 30, 50), cv2.FILLED)
    cv2.putText(img, "Authentication", (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255,255,255), 2)

    # Input display (masked)
    cv2.rectangle(img, (w//2 - 200, 110), (w//2 + 200, 180), (40,40,60), cv2.FILLED)
    masked = "*" * len(state["input"])
    cv2.putText(img, masked, (w//2 - 180, 155), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (255,255,255), 2)
    if state.get("msg"):
        cv2.putText(img, state["msg"], (w//2 - 200, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                    (0,200,50) if state["msg"]=="OK" else (0,100,200), 2)

    # Draw Register and Login buttons (bottom)
    btn_w, btn_h = 220, 64
    margin = 28
    reg_x1 = w//2 - btn_w - 12
    reg_x2 = reg_x1 + btn_w
    reg_y2 = h - margin
    reg_y1 = reg_y2 - btn_h

    log_x1 = w//2 + 12
    log_x2 = log_x1 + btn_w
    log_y1 = reg_y1
    log_y2 = reg_y2

    cv2.rectangle(img, (reg_x1, reg_y1), (reg_x2, reg_y2), (70,120,200), cv2.FILLED)
    cv2.putText(img, "Register", (reg_x1 + 28, reg_y1 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,255,255), 2)

    cv2.rectangle(img, (log_x1, log_y1), (log_x2, log_y2), (70,180,120), cv2.FILLED)
    cv2.putText(img, "Login (DB)", (log_x1 + 18, log_y1 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,255,255), 2)

    clicked = None
    now = time.time()

    # check mouse clicks from home_page mouse callback
    if getattr(home_page, "mouse_clicked", False):
        mx, my = getattr(home_page, "mouse_x", 0), getattr(home_page, "mouse_y", 0)
        if reg_x1 < mx < reg_x2 and reg_y1 < my < reg_y2:
            clicked = "Register"
            home_page.mouse_clicked = False
        elif log_x1 < mx < log_x2 and log_y1 < my < log_y2:
            clicked = "Login"
            home_page.mouse_clicked = False

    # hand-press detection
    if clicked is None and _is_hand_press(hands, reg_x1, reg_y1, reg_x2, reg_y2):
        if now - state.get("last_time", 0) > 0.3:
            clicked = "Register"
            state["last_time"] = now
    if clicked is None and _is_hand_press(hands, log_x1, log_y1, log_x2, log_y2):
        if now - state.get("last_time", 0) > 0.3:
            clicked = "Login"
            state["last_time"] = now

    action = None

    if clicked == "Register":
        # launch register GUI (blocks until closed)
        try:
            subprocess.run([sys.executable, os.path.join(os.getcwd(), "register_page.py")])
        except Exception:
            pass
        # after register, optionally auto-launch login GUI
        try:
            subprocess.run([sys.executable, os.path.join(os.getcwd(), "login_page.py")])
        except Exception:
            pass
        # after login GUI, check marker file
        marker = os.path.join(os.getcwd(), "auth_ok.txt")
        if os.path.exists(marker):
            try:
                os.remove(marker)
            except Exception:
                pass
            action = "home"

    elif clicked == "Login":
        try:
            subprocess.run([sys.executable, os.path.join(os.getcwd(), "login_page.py")])
        except Exception:
            pass
        marker = os.path.join(os.getcwd(), "auth_ok.txt")
        if os.path.exists(marker):
            try:
                os.remove(marker)
            except Exception:
                pass
            action = "home"

    # allow keypad numeric entry as before (optional)
    # keypad omitted for brevity — keep existing keypad handling if present

    return img, state, action