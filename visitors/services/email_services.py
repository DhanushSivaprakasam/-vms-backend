from django.core.mail import send_mail, EmailMessage
from django.conf import settings


class EmailService:

    @staticmethod
    def send_pending_email(visitor):

        subject = "Appointment Request Received"

        message = f"""
            Hi {visitor.name},

            Your appointment request has been received successfully.

            Status : Pending

            We will notify you once your host approves or rejects your request.

            Thank you.
            """
        # print("Inside send_pending_email")
        # print(visitor.email)
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[visitor.email],
            fail_silently=False,
        )



    @staticmethod
    def send_approved_email(visitor, qr_image):

        email = EmailMessage(
            subject="Appointment Approved",
            body=f"""
                        Hello {visitor.name},

                        Your appointment has been approved.

                        Please present the attached QR code at the entrance.

                        Thank you.
                        """,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        to=[visitor.email],
                )
        
        email.attach(
            "visitor_qr.png",
            qr_image.read(),
            "image/png"
        )

        email.send()

    @staticmethod

    def send_rejected_email(visitor):

        subject = "Appointment Rejected"

        message = f"""
                    Hi {visitor.name},

                    We regret to inform you that your appointment request has been rejected.

                    Thank you.
                    """

        send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [visitor.email],
                fail_silently=False
            )        