import tkinter as tk
from tkinter import messagebox
from auth import verify_user
import os, sys

def on_login():
    email = entry_email.get().strip()
    pwd = entry_password.get()
    if not email or not pwd:
        messagebox.showwarning("Validation", "Email and password are required.")
        return
    ok = verify_user(email, pwd)
    if ok:
        # signal successful auth to main app
        try:
            with open(os.path.join(os.getcwd(), "auth_ok.txt"), "w", encoding="utf-8") as f:
                f.write(email)
        except Exception:
            pass
        messagebox.showinfo("Success", "Login successful.")
        root.destroy()
    else:
        messagebox.showerror("Failed", "Login failed (wrong credentials).")

root = tk.Tk()
root.title("Login - Gesture App")
root.geometry("420x200")

tk.Label(root, text="Email").pack(pady=(18,0))
entry_email = tk.Entry(root, width=50)
entry_email.pack()

tk.Label(root, text="Password").pack(pady=(10,0))
entry_password = tk.Entry(root, show="*", width=50)
entry_password.pack()

tk.Button(root, text="Login", width=18, command=on_login).pack(pady=18)

root.mainloop()