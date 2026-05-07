import time
import cv2
import cvzone
from pynput.keyboard import Controller, Key
import pyautogui 

keyboard = Controller()

# Simple Button class
class Button:
    def __init__(self, pos, text, size=[75, 75]):
        self.pos = pos
        self.text = text
        self.size = size

def build_buttons():
    btns = []
    keys = [
        ["Q","W","E","R","T","Y","U","I","O","P"],
        ["A","S","D","F","G","H","J","K","L"],
        ["Z","X","C","V","B","N","M"]
    ]

    # letter buttons - properly spaced
    for i, row in enumerate(keys):
        for j, k in enumerate(row):
            x_pos = 80 * j + 60
            y_pos = 100 * i + 100
            btns.append(Button((x_pos, y_pos), k))

    # control buttons - properly sized
    btns.append(Button((60, 400), "<-", size=[100, 80]))
    btns.append(Button((180, 400), "CapsLk", size=[120, 80]))
    btns.append(Button((320, 400), "enter", size=[120, 80]))
    btns.append(Button((460, 400), "Space", size=[200, 80]))
    btns.append(Button((680, 400), "exit", size=[100, 80]))

    return btns

def render_buttons(img, btns):
    """Draw all buttons with proper fitting."""
    for b in btns:
        x, y = b.pos
        w, h = b.size
        
        # Draw button with rounded corners
        cvzone.cornerRect(img, (x, y, w, h), 15, rt=0)
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 0), cv2.FILLED)
        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 255, 255), 2)
        
        # Calculate text position to center it
        text_size = cv2.getTextSize(b.text, cv2.FONT_HERSHEY_PLAIN, 3, 4)[0]
        text_x = x + (w - text_size[0]) // 2
        text_y = y + (h + text_size[1]) // 2
        
        cv2.putText(img, b.text, (text_x, text_y),
                    cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 4)
    return img

def run_keyboard_frame(img, hands, state, detector):
    mouse_x, mouse_y = pyautogui.position()
    mouse_clicked = False   # ✅ initialize to avoid UnboundLocalError

    """
    Main per-frame function.
    state dict stores: btns, caps_on, last_click_time
    """
    # initialize state if needed
    if not state:
        state = {
            "btns": build_buttons(),
            "caps_on": False,
            "last_click_time": 0
        }

    btns = state["btns"]
    
    # Draw background
    h, w = img.shape[:2]
    cv2.rectangle(img, (0, 0), (w, h), (50, 50, 70), cv2.FILLED)
    
    # Header
    cv2.rectangle(img, (0, 0), (w, 60), (30, 30, 50), cv2.FILLED)
    cv2.putText(img, "Virtual Keyboard - Pinch to Type", (w//2 - 200, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    # Instructions
    cv2.putText(img, "Pinch index & middle fingers over keys to type", 
                (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)
    
    img = render_buttons(img, btns)

    if hands:
        hand = hands[0]
        lm = hand["lmList"]
        ix, iy = lm[8][0], lm[8][1]   # index tip
        mx, my = lm[12][0], lm[12][1] # middle tip

        for b in btns:
            x, y = b.pos
            w, h = b.size

            if x < ix < x + w and y < iy < y + h:
                # highlight button
                cv2.rectangle(img, (x - 5, y - 5),
                              (x + w + 5, y + h + 5),
                              (175, 0, 175), cv2.FILLED)
                
                # Re-draw text on highlighted button
                text_size = cv2.getTextSize(b.text, cv2.FONT_HERSHEY_PLAIN, 3, 4)[0]
                text_x = x + (w - text_size[0]) // 2
                text_y = y + (h + text_size[1]) // 2
                cv2.putText(img, b.text, (text_x, text_y),
                            cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 4)

                # pinch detection (index & middle fingers)
                length, _, _ = detector.findDistance((ix, iy), (mx, my), img)

                if length < 30 and (time.time() - state["last_click_time"]) > 0.6:
                    txt = b.text

                    if txt == "<-":
                        keyboard.press(Key.backspace)
                        keyboard.release(Key.backspace)
                        print("Backspace pressed")

                    elif txt == "CapsLk":
                        state["caps_on"] = not state["caps_on"]
                        # toggle case for alphabet keys
                        for btn in btns:
                            if len(btn.text) == 1 and btn.text.isalpha():
                                btn.text = btn.text.upper() if state["caps_on"] else btn.text.lower()
                        print(f"CapsLock: {'ON' if state['caps_on'] else 'OFF'}")

                    elif txt == "enter":
                        keyboard.press(Key.enter)
                        keyboard.release(Key.enter)
                        print("Enter pressed")

                    elif txt == "Space":
                        keyboard.press(Key.space)
                        keyboard.release(Key.space)
                        print("Space pressed")

                    elif txt == "exit":
                        return img, state, "home"  # tell main loop to go back home

                    else:
                        key_to_press = txt.upper() if state["caps_on"] else txt.lower()
                        keyboard.press(key_to_press)
                        keyboard.release(key_to_press)
                        print(f"Key pressed: {key_to_press}")

                    state["last_click_time"] = time.time()

    # Manual exit button (mouse only)
    exit_x, exit_y = 680, 400
    exit_w, exit_h = 100, 80
    
    # Highlight exit button on mouse hover
    if exit_x < mouse_x < exit_x + exit_w and exit_y < mouse_y < exit_y + exit_h:
        cv2.rectangle(img, (exit_x - 5, exit_y - 5),
                      (exit_x + exit_w + 5, exit_y + exit_h + 5),
                      (175, 0, 175), cv2.FILLED)
        text_size = cv2.getTextSize("exit", cv2.FONT_HERSHEY_PLAIN, 3, 4)[0]
        text_x = exit_x + (exit_w - text_size[0]) // 2
        text_y = exit_y + (exit_h + text_size[1]) // 2
        cv2.putText(img, "exit", (text_x, text_y),
                    cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 4)
        
        if mouse_clicked:
            mouse_clicked = False
            return img, state, "home"

    return img, state, None