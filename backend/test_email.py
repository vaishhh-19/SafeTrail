import os
import sys
import smtplib
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

load_dotenv()

email_user = os.getenv("EMAIL_USER", "").strip()
email_password = os.getenv("EMAIL_PASSWORD", "").strip()

print("=" * 60)
print("🛡️  SafeTrail Email System Diagnostic & Test")
print("=" * 60)

if not email_user or not email_password:
    print("ℹ️  Status: Running in SIMULATION / DEMO MODE.")
    print("   Reason: EMAIL_USER or EMAIL_PASSWORD not set in backend/.env")
    print("\n💡 To enable real Gmail delivery to inboxes:")
    print("   1. Go to Google Account -> Security -> 2-Step Verification")
    print("   2. Scroll to 'App Passwords' and create one for 'SafeTrail'")
    print("   3. Add to backend/.env:")
    print("      EMAIL_USER=your_email@gmail.com")
    print("      EMAIL_PASSWORD=xxxx xxxx xxxx xxxx")
    print("\n   SafeTrail's automated simulation mode is ready for project demos.")
else:
    print(f"📧 Attempting live SMTP authentication as: {email_user} ...")
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587, timeout=12)
        server.starttls()
        server.login(email_user, email_password)
        subject = "Subject: SafeTrail Diagnostic Test\n\n"
        body = "Hello!\n\nThis is a confirmation test email from SafeTrail Emergency System.\nYour email dispatcher is active and functional!"
        server.sendmail(email_user, email_user, subject + body)
        server.quit()
        print(f"✅ Real email sent successfully to {email_user}!")
    except Exception as e:
        print(f"❌ Real SMTP test failed: {e}")
        print("   System automatically falls back to simulation mode for demos.")
print("=" * 60)