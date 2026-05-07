# swipe_page.py
import cv2
import cvzone
import time
from home_page import feature_states


def run_swipe_frame(img, hands, state, detector):
    """
    Runs one frame of the Swipe Control Page.
    Swipe Left/Right gesture for navigation or custom actions.
    Returns (img, state, go_home)
    """

    # Initialize state
    if not state:
        state = {"last_swipe_time": 0, "gesture": None}

    h, w = img.shape[:2]
    
    # Background
    cv2.rectangle(img, (0, 0), (w, h), (50, 50, 70), cv2.FILLED)
    cv2.rectangle(img, (0, 0), (w, 60), (30, 30, 50), cv2.FILLED)
    cv2.putText(img, "Swipe Control Mode", (w//2 - 200, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    # -------- SWIPE ONLY IF ENABLED --------
    if feature_states.get("swipe", False):

        if hands:
            hand = hands[0]
            lm = hand["lmList"]
            cx, cy = lm[9][0], lm[9][1]  # Palm center

            if "start_x" not in state:
                state["start_x"] = cx
                state["gesture"] = None

            dx = cx - state["start_x"]
            now = time.time()

            if abs(dx) > 100 and (now - state["last_swipe_time"]) > 1:
                if dx > 100:
                    state["gesture"] = "RIGHT"
                    print("➡ Swipe Right Detected")
                elif dx < -100:
                    state["gesture"] = "LEFT"
                    print("⬅ Swipe Left Detected")

                state["last_swipe_time"] = now
                state["start_x"] = cx

            if state["gesture"]:
                cv2.putText(img, f"Swipe: {state['gesture']}", (w//2 - 100, h//2),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

        else:
            state.pop("start_x", None)
            cv2.putText(img, "Show hand and swipe left/right",
                        (w//2 - 250, h//2), cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                        (200, 200, 200), 2)

    # -------- SWIPE DISABLED --------
    else:
        cv2.putText(img, "Swipe is disabled. Enable from Home.",
                    (w//2 - 250, h//2), cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                    (200, 200, 200), 2)


    # Exit button
    cv2.rectangle(img, (w - 200, h - 80), (w - 50, h - 30), (70, 70, 90), cv2.FILLED)
    cv2.putText(img, "Exit", (w - 150, h - 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    import pyautogui
    mouse_x, mouse_y = pyautogui.position()
    mouse_clicked = False

    if (w - 200 < mouse_x < w - 50) and (h - 80 < mouse_y < h - 30):
        cv2.rectangle(img, (w - 200, h - 80), (w - 50, h - 30),
                      (175, 0, 175), cv2.FILLED)
        cv2.putText(img, "Exit", (w - 150, h - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        if mouse_clicked:
            return img, state, "home"

    return img, state, None
