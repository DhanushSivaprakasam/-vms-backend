import uuid
import qrcode

from io import BytesIO


class QRService:

    @staticmethod
    def generate_qr(visitor):

        # Generate unique approval code
        approval_code = str(uuid.uuid4())

        # Save into Visitor table
        visitor.approval_code = approval_code
        visitor.save(update_fields=["approval_code"])

        # Generate QR
        qr = qrcode.QRCode(
            version=1,
            box_size=10,
            border=4
        )

        qr.add_data(approval_code)
        qr.make(fit=True)

        image = qr.make_image(fill_color="black", back_color="white")

        buffer = BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)

        return qr, buffer