import cv2
import cvzone
import numpy as np
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import pyautogui 
# Setup audio
try:
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    volRange = volume.GetVolumeRange()
    minVol, maxVol = volRange[0], volRange[1]
    volume_available = True
    print("✅ Audio control initialized successfully")
except Exception as e:
    print(f"❌ Audio control initialization failed: {e}")
    volume_available = False
    minVol, maxVol = -65.25, 0.0  # Default values

def run_volume_frame(img, hands, state, detector):
    """
    Runs one frame of the volume control page.
    - Pinch thumb & index to adjust volume.
    - Smooths changes using linear interpolation.
    - Returns (img, state, go_home).
    """
    if not state:
        state = {"smoothed_vol": minVol}

    h, w = img.shape[:2]
    
    # Draw background
    cv2.rectangle(img, (0, 0), (w, h), (50, 50, 70), cv2.FILLED)
    
    # Header
    cv2.rectangle(img, (0, 0), (w, 60), (30, 30, 50), cv2.FILLED)
    cv2.putText(img, "Volume Control - Pinch & Move Hand", (w//2 - 220, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    if hands:
        hand = hands[0]
        lm = hand['lmList']

        # Thumb tip and Index tip
        x1, y1 = lm[4][0], lm[4][1]
        x2, y2 = lm[8][0], lm[8][1]
        length, info, img = detector.findDistance((x1, y1), (x2, y2), img)

        # visualize pinch
        cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
        cv2.circle(img, (x2, y2), 10, (255, 0, 255), cv2.FILLED)
        cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)

        # map distance to volume
        vol = np.interp(length, [30, 200], [minVol, maxVol])
        volBar = np.interp(length, [30, 200], [400, 150])
        volPercent = np.interp(length, [30, 200], [0, 100])

        # smoothing (lerp)
        state["smoothed_vol"] = state["smoothed_vol"] * 0.7 + vol * 0.3
        
        # Set volume if audio control is available
        if volume_available:
            try:
                volume.SetMasterVolumeLevel(state["smoothed_vol"], None)
            except Exception as e:
                cv2.putText(img, "Audio Control Error", (w//2 - 100, h//2),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        # draw volume bar
        cv2.rectangle(img, (50, 150), (85, 400), (0, 0, 0), 3)
        cv2.rectangle(img, (50, int(volBar)), (85, 400), (0, 255, 0), cv2.FILLED)
        cv2.putText(img, f'{int(volPercent)} %', (40, 450),
                    cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 3)

        # Volume level text
        cv2.putText(img, f"Volume: {int(volPercent)}%", (150, 300),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    else:
        # show idle message
        cv2.putText(img, "Show hand and pinch to control volume",
                    (w//2 - 250, h//2), cv2.FONT_HERSHEY_SIMPLEX, 1, (200, 200, 200), 2)

    # Audio control status
    if not volume_available:
        cv2.putText(img, "Audio Control: Simulation Mode", (w//2 - 180, h-200),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 165, 0), 2)

        # Manual exit button (mouse only)
    cv2.rectangle(img, (w-200, h-80), (w-50, h-30), (70, 70, 90), cv2.FILLED)
    cv2.putText(img, "Exit", (w-150, h-40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # Get mouse position
    import pyautogui
    mouse_x, mouse_y = pyautogui.position()
    mouse_clicked = False  # (placeholder for actual click detection)

    # Highlight and detect exit button
    if (w - 200 < mouse_x < w - 50) and (h - 80 < mouse_y < h - 30):
        cv2.rectangle(img, (w - 200, h - 80), (w - 50, h - 30), (175, 0, 175), cv2.FILLED)
        cv2.putText(img, "Exit", (w - 150, h - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        if mouse_clicked:
            mouse_clicked = False
            return img, state, "home"
    return img, state, None
