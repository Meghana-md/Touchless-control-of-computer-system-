import cv2
import cvzone
import pyautogui
import numpy as np

# PyAutoGUI settings
pyautogui.FAILSAFE = False
screen_width, screen_height = pyautogui.size()

def run_mouse_frame(img, hands, state, detector, enabled_pages=None, current_index=0):
    """
    Mouse control using hand gestures
    - Index finger for cursor movement
    - Thumb-index pinch for left click
    - Middle-index pinch for right click
    """
    # Import home_page to access mouse variables
    import home_page
    
    if not state:
        state = {
            "last_click_time": 0,
            "click_cooldown": 0.5
        }
    
    h, w = img.shape[:2]
    
    # Draw background
    cv2.rectangle(img, (0, 0), (w, h), (50, 50, 70), cv2.FILLED)
    
    # Header
    cv2.rectangle(img, (0, 0), (w, 60), (30, 30, 50), cv2.FILLED)
    cv2.putText(img, "Mouse Control - Index Finger to Move", (w//2 - 220, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    instructions = [
        "Index Finger: Move Cursor",
        "Thumb+Index Pinch: Left Click", 
        "Middle+Index Pinch: Right Click",
        "Two Fingers: Drag & Scroll"
    ]
    
    for i, text in enumerate(instructions):
        cv2.putText(img, text, (50, 100 + i*30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 255), 2)

    if hands:
        hand = hands[0]
        lmList = hand["lmList"]
        
        if len(lmList) >= 21:
            # Get finger tips
            index_tip = lmList[8]
            thumb_tip = lmList[4]
            middle_tip = lmList[12]
            
            # Convert hand position to screen coordinates
            screen_x = np.interp(index_tip[0], [0, w], [0, screen_width])
            screen_y = np.interp(index_tip[1], [0, h], [0, screen_height])
            
            # Move cursor
            pyautogui.moveTo(screen_x, screen_y)
            
            # Draw cursor
            cv2.circle(img, (index_tip[0], index_tip[1]), 10, (0, 255, 0), cv2.FILLED)
            
            # Check for left click (thumb-index pinch)
            thumb_index_dist, _, _ = detector.findDistance(thumb_tip[:2], index_tip[:2], img)
            if thumb_index_dist < 40:
                cv2.putText(img, "LEFT CLICK", (index_tip[0]+20, index_tip[1]),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                current_time = cv2.getTickCount() / cv2.getTickFrequency()
                if current_time - state["last_click_time"] > state["click_cooldown"]:
                    pyautogui.click()
                    state["last_click_time"] = current_time
            
            # Check for right click (middle-index pinch)
            middle_index_dist, _, _ = detector.findDistance(middle_tip[:2], index_tip[:2], img)
            if middle_index_dist < 40:
                cv2.putText(img, "RIGHT CLICK", (index_tip[0]+20, index_tip[1]),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                current_time = cv2.getTickCount() / cv2.getTickFrequency()
                if current_time - state["last_click_time"] > state["click_cooldown"]:
                    pyautogui.rightClick()
                    state["last_click_time"] = current_time

    # Manual exit button (mouse only)
    cv2.rectangle(img, (w-200, h-80), (w-50, h-30), (70, 70, 90), cv2.FILLED)
    cv2.putText(img, "Home", (w-170, h-40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Check for exit via mouse only (no gesture exit)
    if (w-200 < home_page.mouse_x < w-50) and (h-80 < home_page.mouse_y < h-30):
        cv2.rectangle(img, (w-200, h-80), (w-50, h-30), (175, 0, 175), cv2.FILLED)
        cv2.putText(img, "Home", (w-170, h-40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        if home_page.mouse_clicked:
            home_page.mouse_clicked = False
            return img, state, "home"
    
    # Navigation buttons (Next/Previous)
    if enabled_pages and len(enabled_pages) > 1:
        # Previous button
        if current_index > 0:
            prev_x, prev_y = 50, h-80
            prev_w, prev_h = 150, 50
            cv2.rectangle(img, (prev_x, prev_y), (prev_x + prev_w, prev_y + prev_h), (70, 70, 90), cv2.FILLED)
            cv2.putText(img, "Previous", (prev_x + 20, prev_y + 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            if prev_x < home_page.mouse_x < prev_x + prev_w and prev_y < home_page.mouse_y < prev_y + prev_h:
                cv2.rectangle(img, (prev_x, prev_y), (prev_x + prev_w, prev_y + prev_h), (100, 100, 200), 2)
                if home_page.mouse_clicked:
                    home_page.mouse_clicked = False
                    return img, state, "previous"
        
        # Next button
        if current_index < len(enabled_pages) - 1:
            next_x, next_y = w-370, h-80
            next_w, next_h = 150, 50
            cv2.rectangle(img, (next_x, next_y), (next_x + next_w, next_y + next_h), (70, 70, 90), cv2.FILLED)
            cv2.putText(img, "Next", (next_x + 40, next_y + 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            if next_x < home_page.mouse_x < next_x + next_w and next_y < home_page.mouse_y < next_y + next_h:
                cv2.rectangle(img, (next_x, next_y), (next_x + next_w, next_y + next_h), (100, 100, 200), 2)
                if home_page.mouse_clicked:
                    home_page.mouse_clicked = False
                    return img, state, "next"

    return img, state, None