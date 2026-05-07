import cv2
import cvzone
import numpy as np

# Global mouse state
mouse_x, mouse_y = -1, -1
mouse_clicked = False
feature_states = {
    "keyboard": False,
    "mouse": False,
    "volume": False,
    "lock": False,
    "swipe": False

}

def home_mouse_callback(event, x, y, flags, param):
    global mouse_x, mouse_y, mouse_clicked
    mouse_x, mouse_y = x, y
    if event == cv2.EVENT_LBUTTONDOWN:
        mouse_clicked = True

class ToggleSwitch:
    def __init__(self, pos, state=False):
        self.pos = pos
        self.state = state
        self.size = (80, 40)
        
    def draw(self, img):
        x, y = self.pos
        w, h = self.size
        
        # Background
        color = (0, 255, 0) if self.state else (100, 100, 100)
        cv2.rectangle(img, (x, y), (x + w, y + h), color, cv2.FILLED)
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 0), 2)
        
        # Toggle circle
        circle_x = x + w - 20 if self.state else x + 20
        cv2.circle(img, (circle_x, y + h//2), 15, (255, 255, 255), cv2.FILLED)
        
        return img
        
    def is_clicked(self, x, y):
        px, py = self.pos
        w, h = self.size
        return px <= x <= px + w and py <= y <= py + h

# Home page buttons with toggle switches
HOME_BUTTONS = [
    # Column 1
    {"pos": (50, 120), "size": (280, 70), "text": "Virtual Keyboard", "page": "keyboard", "toggle": (350, 120)},
    {"pos": (50, 210), "size": (280, 70), "text": "Mouse Control", "page": "mouse", "toggle": (350, 210)},
    {"pos": (50, 300), "size": (280, 70), "text": "Volume Control", "page": "volume", "toggle": (350, 300)},    
    {"pos": (50, 390), "size": (280, 70), "text": "Lock Screen", "page": "lock", "toggle": (350, 390)},    
    {"pos": (50, 480), "size": (280, 70), "text": "swipe Screen", "page": "swipe", "toggle": (350, 480)},    

    ]

toggle_switches = {}

def init_toggles():
    global toggle_switches
    for btn in HOME_BUTTONS:
        if btn["toggle"]:
            toggle_switches[btn["page"]] = ToggleSwitch(btn["toggle"], feature_states[btn["page"]])

def draw_home(img, hands):
    global mouse_x, mouse_y, mouse_clicked, toggle_switches
    
    h, w, _ = img.shape
    
    # Modern background gradient
    for i in range(h):
        color = np.array([240, 240, 240]) - (i / h) * 40
        cv2.line(img, (0, i), (w, i), color.astype(int).tolist(), 1)
    
    # Header
    cv2.rectangle(img, (0, 0), (w, 70), (50, 50, 80), cv2.FILLED)
    cv2.putText(img, "Gesture Control Dashboard", (w//2 - 200, 45),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
    
    # Count enabled features
    enabled_count = sum(feature_states.values())
    
    # Status bar
    cv2.rectangle(img, (0, h-40), (w, h), (60, 60, 80), cv2.FILLED)
    status_text = f"Enabled Features: {enabled_count} | Click toggles to enable | Swipe to navigate"
    cv2.putText(img, status_text, (20, h-10), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    selected_page = None
    
    # Draw buttons and toggle switches
    for b in HOME_BUTTONS:
        x, y = b["pos"]
        bw, bh = b["size"]
        
        # Button
        cvzone.cornerRect(img, (x, y, bw, bh), 15, rt=0)
        button_color = (70, 70, 90) if not b.get("toggle") else (60, 80, 120)
        cv2.rectangle(img, (x, y), (x+bw, y+bh), button_color, cv2.FILLED)
        cv2.rectangle(img, (x, y), (x+bw, y+bh), (30, 30, 30), 2)
        
        # Button text
        text_color = (255, 255, 255)
        text_size = 0.6 if len(b["text"]) > 15 else 0.7
        cv2.putText(img, b["text"], (x+15, y+45),
                    cv2.FONT_HERSHEY_SIMPLEX, text_size, text_color, 2)
        
        # Toggle switch
        if b["toggle"] and b["page"] in toggle_switches:
            toggle_switches[b["page"]].draw(img)
            
            # Toggle state text
            state_text = "ON" if toggle_switches[b["page"]].state else "OFF"
            state_color = (0, 255, 0) if toggle_switches[b["page"]].state else (100, 100, 100)
            cv2.putText(img, state_text, (b["toggle"][0] + 85, b["toggle"][1] + 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, state_color, 2)
        
        # Mouse hover effect
        if x < mouse_x < x+bw and y < mouse_y < y+bh:
            cv2.rectangle(img, (x, y), (x+bw, y+bh), (100, 100, 200), 3)
            if mouse_clicked:
                if b["toggle"]:
                    # Toggle the switch
                    toggle_switches[b["page"]].state = not toggle_switches[b["page"]].state
                    feature_states[b["page"]] = toggle_switches[b["page"]].state
                    print(f"Toggled {b['text']}: {toggle_switches[b['page']].state}")
                else:
                    selected_page = b["page"]
                    print(f"Selected page: {b['text']}")
                mouse_clicked = False
    
    # Handle toggle switch clicks
    selected_button = None 
    if selected_button == "Swipe":
      app_state["swipe"] = not app_state["swipe"]
      print("Toggled swipe:", app_state["swipe"])
      pass


    if mouse_clicked:
        for page, toggle in toggle_switches.items():
            if toggle.is_clicked(mouse_x, mouse_y):
                toggle.state = not toggle.state
                feature_states[page] = toggle.state
                print(f"Toggled {page}: {toggle.state}")
                mouse_clicked = False
                break
    
    # Draw Continue button if features are enabled
    if enabled_count > 0:
        continue_x, continue_y = 470, 490
        continue_w, continue_h = 280, 70
        
        cv2.rectangle(img, (continue_x, continue_y), (continue_x + continue_w, continue_y + continue_h), 
                     (0, 150, 0), cv2.FILLED)
        cv2.rectangle(img, (continue_x, continue_y), (continue_x + continue_w, continue_y + continue_h), 
                     (255, 255, 255), 2)
        
        cv2.putText(img, f"Continue ({enabled_count} Enabled)", (continue_x + 20, continue_y + 45),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Check continue button click
        if continue_x < mouse_x < continue_x + continue_w and continue_y < mouse_y < continue_y + continue_h:
            cv2.rectangle(img, (continue_x, continue_y), (continue_x + continue_w, continue_y + continue_h), 
                         (0, 200, 0), 3)
            if mouse_clicked:
                mouse_clicked = False
                # Navigate to first enabled feature
                for page in ["keyboard", "mouse", "volume","lock"]:
                    if feature_states[page]:
                        selected_page = page
                        break
    
    return img, selected_page

def check_home_interaction(img, hands, detector):
    return draw_home(img, hands)

# Initialize toggles
init_toggles()