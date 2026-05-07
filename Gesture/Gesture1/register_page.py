import tkinter as tk
from tkinter import messagebox
from auth import register_user

def on_register():
    email = entry_email.get().strip()
    username = entry_username.get().strip()
    pwd = entry_password.get()
    pwd2 = entry_password2.get()
    if not email or not pwd:
        messagebox.showwarning("Validation", "Email and password are required.")
        return
    if pwd != pwd2:
        messagebox.showwarning("Validation", "Passwords do not match.")
        return
    ok = register_user(email, username, pwd)
    if ok:
        messagebox.showinfo("Success", "User registered.")
        root.destroy()
    else:
        messagebox.showerror("Failed", "Registration failed (check console for details).")

root = tk.Tk()
root.title("Register - Gesture App")
root.geometry("420x260")

tk.Label(root, text="Email").pack(pady=(12,0))
entry_email = tk.Entry(root, width=50)
entry_email.pack()

tk.Label(root, text="Username (optional)").pack(pady=(8,0))
entry_username = tk.Entry(root, width=50)
entry_username.pack()

tk.Label(root, text="Password").pack(pady=(8,0))
entry_password = tk.Entry(root, show="*", width=50)
entry_password.pack()

tk.Label(root, text="Confirm Password").pack(pady=(8,0))
entry_password2 = tk.Entry(root, show="*", width=50)
entry_password2.pack()

tk.Button(root, text="Register", width=18, command=on_register).pack(pady=14)

root.mainloop()