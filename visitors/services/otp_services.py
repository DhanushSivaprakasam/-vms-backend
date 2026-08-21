import random

from django.core.cache import cache


class OTPService:

    @staticmethod
    def generate_otp():
        return str(random.randint(1000, 9999))

    @staticmethod
    def create_approval_otp(visitor, timeout=300):
        otp = OTPService.generate_otp()

        visitor.approval_code = otp
        visitor.save(update_fields=["approval_code"])

        cache.set(
            f"visitor:{visitor.visitor_id}:otp",
            otp,
            timeout=timeout
        )
        
        # print("OTP Generated:", otp)
        # print("Stored Immediately:", cache.get(f"visitor:{visitor.visitor_id}:otp"))
        return otp
    
    @staticmethod
    def verify_otp(visitor, otp):
        key = f"visitor:{visitor.visitor_id}:otp"
        # print("Visitor ID:", visitor.visitor_id)
        # print("Redis Key:", key)
        stored_otp = cache.get(key)
        # print("Stored OTP:", stored_otp)
        # print("Entered OTP:", otp)
        return stored_otp == otp