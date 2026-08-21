import random
from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings

def generate_otp():
    return str(random.randint(100000, 999999))

def save_otp(email, otp):
    cache_key = f"password_reset_otp_{email}"
    cache.set(cache_key, otp, timeout=settings.OTP_EXPIRY_SECONDS)

    print("OTP Saved:", otp)
    print("Cache Read:", cache.get(cache_key))

def verify_otp(email, otp):
    cache_key = f"password_reset_otp_{email}"
    stored_otp = cache.get(cache_key)

    print("Entered OTP :", otp)
    print("Stored OTP  :", stored_otp)

    if stored_otp and stored_otp == otp:
        cache.delete(cache_key)
        return True
    return False

def send_otp_email(email, otp):
    send_mail(
        subject="Your Password Reset OTP",
        message=f"Your OTP is: {otp}\n\nValid for 5 minutes. Do not share it.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )