import cv2
import cvzone
import time
import platform
import subprocess
import pyautogui  # ✅ Added to detect mouse position and clicks

def fingers_up(hand):
    """Check which fingers are up"""
    lmList = hand["lmList"]
    tips = [4, 8, 12, 16, 20]  # Finger tips
    fingers = []
    
    # Thumb
    if lmList[tips[0]][0] > lmList[tips[0] - 1][0]:
        fingers.append(1)
    else:
        fingers.append(0)
    
    # Other fingers
    for tip in tips[1:]:
        if lmList[tip][1] < lmList[tip - 2][1]:
            fingers.append(1)
        else:
            fingers.append(0)
    
    return fingers


def lock_screen():
    """Lock the screen based on OS"""
    system = platform.system()
    try:
        if system == "Windows":
            subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
            return True
        elif system == "Darwin":  # macOS
            subprocess.run(["pmset", "displaysleepnow"])
            return True
        elif system == "Linux":
            subprocess.run(["gnome-screensaver-command", "-l"])
            return True
        return False
    except Exception as e:
        print(f"Lock screen failed: {e}")
        return False


def run_lock_frame(img, hands, state, detector):
    """
    Lock screen using fist gesture
    - Closed fist for 3 seconds locks screen
    """
    if not state:
        state = {
            "gesture_start_time": 0,
            "gesture_held": False,
            "screen_locked": False
        }
    
    h, w = img.shape[:2]
    
    # Background
    cv2.rectangle(img, (0, 0), (w, h), (50, 50, 70), cv2.FILLED)
    
    # Header
    cv2.rectangle(img, (0, 0), (w, 60), (30, 30, 50), cv2.FILLED)
    cv2.putText(img, "Screen Lock - Fist Gesture", (w//2 - 180, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    # Instructions
    instructions = [
        "Gesture: Make a fist ✊",
        "Hold fist for 3 seconds to lock screen",
        "Security feature to protect your computer",
        "Works on Windows, Mac, and Linux"
    ]
    
    for i, instruction in enumerate(instructions):
        cv2.putText(img, instruction, (50, 100 + i*35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 255), 2)
    
    current_time = time.time()
    fist_detected = False
    
    # Detect hand gestures
    if hands:
        hand = hands[0]
        fingers = fingers_up(hand)
        
        # Check for fist (all fingers down)
        if fingers == [0, 0, 0, 0, 0]:
            fist_detected = True
            
            # Start or continue gesture timer
            if not state["gesture_held"]:
                state["gesture_start_time"] = current_time
                state["gesture_held"] = True
            
            hold_duration = current_time - state["gesture_start_time"]
            countdown_value = max(0, 3 - int(hold_duration))
            
            # Countdown circle
            center_x, center_y = w//2, h//2
            radius = 80
            
            if hold_duration < 3:
                progress = hold_duration / 3
                angle = int(360 * progress)
                cv2.circle(img, (center_x, center_y), radius, (50, 50, 50), -1)
                cv2.ellipse(img, (center_x, center_y), (radius, radius), 0, 0, angle, (0, 0, 255), 10)
                cv2.putText(img, str(countdown_value), (center_x-15, center_y+10),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
                cv2.putText(img, "Hold fist to lock...", (center_x-80, center_y+70),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
            
            # Lock screen after 3 seconds
            if hold_duration >= 3 and not state["screen_locked"]:
                success = lock_screen()
                if success:
                    cv2.putText(img, "✅ SCREEN LOCKED!", (w//2 - 150, h//2 + 120),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                    state["screen_locked"] = True
                else:
                    cv2.putText(img, "❌ LOCK FAILED!", (w//2 - 120, h//2 + 120),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
        else:
            state["gesture_held"] = False
            state["screen_locked"] = False
    
    else:
        state["gesture_held"] = False
    
    # Status text
    if fist_detected:
        hold_duration = current_time - state["gesture_start_time"]
        status_text = f"Fist detected: {hold_duration:.1f}s / 3.0s"
        status_color = (0, 0, 255) if hold_duration < 3 else (0, 255, 0)
        cv2.putText(img, status_text, (w//2 - 150, h-150),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
    else:
        cv2.putText(img, "Show fist gesture to lock screen", (w//2 - 200, h-150),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Exit button
    cv2.rectangle(img, (w-200, h-80), (w-50, h-30), (70, 70, 90), cv2.FILLED)
    cv2.putText(img, "Exit", (w-150, h-40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Check mouse interaction for Exit
    mouse_x, mouse_y = pyautogui.position()
    go_home = None

    if (w - 200 < mouse_x < w - 50) and (h - 80 < mouse_y < h - 30):
        # Hover effect
        cv2.rectangle(img, (w-200, h-80), (w-50, h-30), (175, 0, 175), cv2.FILLED)
        cv2.putText(img, "Exit", (w-150, h-40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        if pyautogui.mouseDown():
            go_home = "home"
    
    return img, state, go_home
