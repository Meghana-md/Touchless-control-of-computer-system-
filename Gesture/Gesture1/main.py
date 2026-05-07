import time
import cv2
from cvzone.HandTrackingModule import HandDetector
import home_page
import keyboard_page
import volume_page
import mouse_page
import lock_screen_page
import pyautogui  # optional, for actions
import auth_page

class GestureApp:
    def __init__(self):
        # App Pages (auth first)
        self.pages = ["auth", "home", "keyboard", "mouse", "volume", "lock"]
        self.current_index = 0

        # keep per-page state
        self.app_state = {
            "auth": {"authenticated": False},
            "keyboard": {},
            "volume": {},
            "mouse": {},
            "lock": {},
            "swipe": False
        }
        # Initialize Camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(3, 1280)
        self.cap.set(4, 720)

        # Hand Detector
        self.detector = HandDetector(detectionCon=0.7, maxHands=1)
         # Swipe Navigation
        self.prev_center_x = None
        self.swipe_cooldown = 0.6
        self.last_swipe_time = 0
        self.swipe_data = None
        

        # Swipe Navigation
        self.prev_center_x = None
        self.swipe_cooldown = 0.6
        self.last_swipe_time = 0
        self.swipe_data = None

    # ---------------- Window Setup ---------------- #
    def setup_window(self):
        cv2.namedWindow("Gesture Control App")
        cv2.setMouseCallback("Gesture Control App", home_page.home_mouse_callback)

    # ---------------- Swipe Navigation ---------------- #
    def handle_navigation(self, hands):
        if not hands:
            return

        hand = hands[0]
        cx = hand["center"][0]

        if self.prev_center_x is not None:
            dx = cx - self.prev_center_x
            now = time.time()

            if abs(dx) > 80 and (now - self.last_swipe_time) > self.swipe_cooldown:
                if dx > 0:
                    self.current_index = (self.current_index - 1) % len(self.pages)
                else:
                    self.current_index = (self.current_index + 1) % len(self.pages)

                print(f"Switched to page: {self.pages[self.current_index]}")
                self.last_swipe_time = now

        self.prev_center_x = cx
    # ---------------- Button Press Detection ---------------- #
    def is_hand_press(self, hands, x1, y1, x2, y2, dist_thresh=40):
        """Return True if first hand's index tip is inside rect and index-thumb distance < dist_thresh."""
        if not hands:
            return False
        hand = hands[0]
        lm = hand.get("lmList", None)
        if not lm or len(lm) < 13:
            return False
        ix, iy = lm[8][0], lm[8][1]   # index fingertip
        tx, ty = lm[4][0], lm[4][1]   # thumb tip
        if not (x1 < ix < x2 and y1 < iy < y2):
            return False
        dx = ix - tx
        dy = iy - ty
        dist = (dx*dx + dy*dy) ** 0.5
        return dist < dist_thresh


    # ---------------- Main Frame Logic ---------------- #
    def run_frame(self):
        success, img = self.cap.read()
        if not success:
            return False, None

        img = cv2.flip(img, 1)
        # Robust handling for different findHands return orders:
        # Some versions return (img, hands), some (hands, img), some only img.
        res = self.detector.findHands(img)
        hands = []
        if isinstance(res, tuple) and len(res) == 2:
            first, second = res
            # if first is a list -> (hands, img)
            if isinstance(first, list):
                hands = first
                img = second
            else:
                img = first
                hands = second
        else:
            # single return (img) -> no hands detected returned
            img = res
            hands = []

        page_name = self.pages[self.current_index]
        go_home = None
         # -------- Force authentication: if not authenticated, stay on auth page --------
        if not self.app_state.get("auth", {}).get("authenticated", False):
            # always present the auth page until authenticated
            self.current_index = self.pages.index("auth")
            page_name = "auth"
            # Handle auth page
        if page_name == "auth":
            img, self.app_state["auth"], action = auth_page.run_auth_frame(
                img, hands, self.app_state.get("auth", {}), self.detector
            )
            if action == "home":
                # mark authenticated and go to Home
                self.app_state["auth"]["authenticated"] = True
                self.current_index = self.pages.index("home")
                page_name = "home"
    # Route to respective page
        if page_name == "home":
            img, chosen = home_page.check_home_interaction(img, hands, self.detector)
            if chosen and chosen in self.pages:
                self.current_index = self.pages.index(chosen)

        elif page_name == "keyboard":
            if home_page.feature_states.get("keyboard", False):
                img, self.app_state["keyboard"], go_home = keyboard_page.run_keyboard_frame(
                    img, hands, self.app_state["keyboard"], self.detector
                )
            else:
                img, maybe_home = self.draw_feature_disabled(img, "Virtual Keyboard")
                if maybe_home:
                    go_home = maybe_home

        elif page_name == "mouse":
            if home_page.feature_states.get("mouse", False):
                img, self.app_state["mouse"], go_home = mouse_page.run_mouse_frame(
                    img, hands, self.app_state["mouse"], self.detector
                ) 
            else:
                img, maybe_home = self.draw_feature_disabled(img, "Mouse Control")
                if maybe_home:
                    go_home = maybe_home

        elif page_name == "volume":
            if home_page.feature_states.get("volume", False):
                img, self.app_state["volume"], go_home = volume_page.run_volume_frame(
                    img, hands, self.app_state["volume"], self.detector
                )
            else:
                img, maybe_home = self.draw_feature_disabled(img, "Volume Control")
                if maybe_home:
                    go_home = maybe_home

        elif page_name == "lock":
            if home_page.feature_states.get("lock", False):
                img, self.app_state["lock"], go_home = lock_screen_page.run_lock_frame(
                    img, hands, self.app_state["lock"], self.detector
                )
            else:
                img, maybe_home = self.draw_feature_disabled(img, "Lock Screen")
                if maybe_home:
                    go_home = maybe_home

    # ---------------------------------------------
    # ✅ Swipe Control - only works when enabled
    # ---------------------------------------------
        if home_page.feature_states.get("swipe", False):
            if hands:
                hand = hands[0]
                lm = hand["lmList"]
                cx, cy = lm[9][0], lm[9][1]  # palm center

                if not hasattr(self, "swipe_data") or self.swipe_data is None:
                    self.swipe_data = {"start_x": cx, "last_time": 0}

                dx = cx - self.swipe_data["start_x"]
                now = time.time()

                if abs(dx) > 120 and (now - self.swipe_data["last_time"]) > 1:
                    if dx > 120:
                        print("➡ Swipe Right Detected")
                        cv2.putText(img, "Swipe →", (50, 100),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                    elif dx < -120:
                        print("⬅ Swipe Left Detected")
                        cv2.putText(img, "Swipe ←", (50, 100),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

                    self.swipe_data["last_time"] = now
                    self.swipe_data["start_x"] = cx

        # Navigation gestures only if Swipe is enabled
            self.handle_navigation(hands)
        else:
        # Reset any stored swipe/navigation data when feature is disabled
            self.prev_center_x = None
            self.swipe_data = None

    # Update window title
        active_features = sum(1 for v in home_page.feature_states.values() if v)
        cv2.setWindowTitle(
            "Gesture Control App",
            f"Gesture Control - {page_name.title()} | Active Features: {active_features}"
        )

         # ---------------- Logout button (top-right) ----------------
        h, w = img.shape[:2]
        lx1, ly1, lw, lh = w - 140 - 18, 14, 140, 42
        lx2, ly2 = lx1 + lw, ly1 + lh
        if self.app_state.get("auth", {}).get("authenticated", False):
            cv2.rectangle(img, (lx1, ly1), (lx2, ly2), (80, 60, 200), cv2.FILLED)
            cv2.putText(img, "Logout", (lx1 + 18, ly1 + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
            # mouse click logout
            if getattr(home_page, "mouse_clicked", False):
                mx, my = getattr(home_page, "mouse_x", 0), getattr(home_page, "mouse_y", 0)
                if lx1 < mx < lx2 and ly1 < my < ly2:
                    home_page.mouse_clicked = False
                    self.app_state["auth"]["authenticated"] = False
                    self.current_index = self.pages.index("auth")
            # hand-press logout
            if self.is_hand_press(hands, lx1, ly1, lx2, ly2):
                self.app_state["auth"]["authenticated"] = False
                self.current_index = self.pages.index("auth")
                
        # ---------- Back & Next Buttons (right-side corner) ----------
        h, w = img.shape[:2]
        btn_w, btn_h = 160, 56
        margin = 18
        # Next button (bottom-right)
        next_x2 = w - margin
        next_x1 = next_x2 - btn_w
        next_y2 = h - margin
        next_y1 = next_y2 - btn_h
        # Back button (stacked above Next)
        back_x2 = next_x2
        back_x1 = next_x1
        back_y2 = next_y1 - margin
        back_y1 = back_y2 - btn_h

        # Check hand press / mouse click
        back_pressed = False
        next_pressed = False
        # Mouse click (from home_page mouse callback)
        if getattr(home_page, "mouse_clicked", False):
            mx, my = getattr(home_page, "mouse_x", 0), getattr(home_page, "mouse_y", 0)
            if back_x1 < mx < back_x2 and back_y1 < my < back_y2:
                back_pressed = True
                home_page.mouse_clicked = False
            elif next_x1 < mx < next_x2 and next_y1 < my < next_y2:
                next_pressed = True
                home_page.mouse_clicked = False

        # Hand press
        if not back_pressed and self.is_hand_press(hands, back_x1, back_y1, back_x2, back_y2):
            back_pressed = True
        if not next_pressed and self.is_hand_press(hands, next_x1, next_y1, next_x2, next_y2):
            next_pressed = True

        # Draw buttons with visual feedback when pressed
        # Back
        color_back = (40, 180, 120) if back_pressed else (70, 120, 200)
        cv2.rectangle(img, (back_x1, back_y1), (back_x2, back_y2), color_back, cv2.FILLED)
        cv2.putText(img, "Back", (back_x1 + 22, back_y1 + 36),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
        # Next
        color_next = (40, 180, 120) if next_pressed else (70, 120, 200)
        cv2.rectangle(img, (next_x1, next_y1), (next_x2, next_y2), color_next, cv2.FILLED)
        cv2.putText(img, "Next", (next_x1 + 36, next_y1 + 36),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

        # Apply actions
        if back_pressed:
            self.current_index = (self.current_index - 1) % len(self.pages)
            time.sleep(0.18)  # small debounce to avoid multiple rapid triggers
        if next_pressed:
            self.current_index = (self.current_index + 1) % len(self.pages)
            time.sleep(0.18)

        if go_home:
            self.current_index = self.pages.index("home")

        return True, img

    # ---------------- Disabled Feature Screen ---------------- #
    def draw_feature_disabled(self, img, feature_name):
        h, w = img.shape[:2]

        cv2.rectangle(img, (0, 0), (w, h), (50, 50, 70), cv2.FILLED)
        cv2.rectangle(img, (0, 0), (w, 80), (30, 30, 50), cv2.FILLED)
        cv2.putText(img, f"{feature_name} - Disabled", (w // 2 - 180, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

        cv2.putText(img, "This feature is currently disabled", (w // 2 - 250, h // 2 - 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (200, 200, 200), 2)
        cv2.putText(img, "Go to Home and enable it using the toggle switch", (w // 2 - 320, h // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)

        # Move Exit button to bottom-left to avoid overlapping right-side Next button
        exit_x1, exit_y1 = 20, h - 80
        exit_x2, exit_y2 = 170, h - 30
        cv2.rectangle(img, (exit_x1, exit_y1), (exit_x2, exit_y2), (70, 70, 90), cv2.FILLED)
        cv2.putText(img, "Exit", (exit_x1 + 40, exit_y1 + 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        # Handle exit via mouse click (now bottom-left)
        if getattr(home_page, "mouse_clicked", False):
            mx, my = getattr(home_page, "mouse_x", 0), getattr(home_page, "mouse_y", 0)
            if (exit_x1 < mx < exit_x2) and (exit_y1 < my < exit_y2):
                home_page.mouse_clicked = False
                return img, "home"

        return img, None
    # ---------------- App Runner ---------------- #
    def run(self):
            self.setup_window()
            print("✅ Gesture Control App started successfully")

            while True:
                success, img = self.run_frame()
                if not success:
                    break

                cv2.imshow("Gesture Control App", img)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            self.cap.release()
            cv2.destroyAllWindows()


# ---------------- Entry Point ---------------- #
def main():
    app = GestureApp()
    app.run()


if __name__ == "__main__":
    main()
