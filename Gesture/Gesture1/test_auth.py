from auth import register_user, verify_user

print("🔍 Testing database connection and authentication...\n")

try:
    print("🧩 Registering new user:")
    success = register_user("test@example.com", "testuser", "mypassword")
    print("✅ User registered successfully!" if success else "⚠️ User already exists.")

    print("\n🧩 Testing login with correct credentials:")
    if verify_user("test@example.com", "mypassword"):
        print("✅ Login successful!")
    else:
        print("❌ Login failed with correct credentials.")

    print("\n🧩 Testing login with wrong password:")
    if not verify_user("test@example.com", "wrongpass"):
        print("✅ Login correctly failed with wrong password.")
    else:
        print("❌ Login succeeded incorrectly with wrong password!")

except Exception as e:
    print("💥 Error occurred:", e)
