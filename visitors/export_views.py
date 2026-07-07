# from datetime import timedelta
# import csv

# from django.http import HttpResponse
# from django.utils import timezone
# from rest_framework.views import APIView

# from openpyxl import Workbook

# from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
# from reportlab.lib import colors
# from reportlab.lib.pagesizes import landscape, A4

# from .models import Visitor


# class BaseVisitorReportAPIView(APIView):

#     # ---------------- PDF ----------------
#     def generate_pdf(self, visitors, filename):

#         response = HttpResponse(content_type="application/pdf")
#         response["Content-Disposition"] = f'attachment; filename="{filename}.pdf"'

#         doc = SimpleDocTemplate(response, pagesize=landscape(A4))

#         data = [[
#             "Visitor ID",
#             "Name",
#             "Mobile",
#             "Organization",
#             "Department",
#             "Host",
#             "Check-In"
#         ]]

#         for v in visitors:
#             data.append([
#                 v.visitor_id,
#                 v.name,
#                 v.mobile,
#                 v.org_id.org_name if v.org_id else "",
#                 v.department.department_name if v.department else "",
#                 v.host.username if v.host else "",
#                 v.check_in.strftime("%d-%m-%Y %H:%M") if v.check_in else "",
#             ])

#         table = Table(data)
#         table.setStyle(TableStyle([
#             ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
#             ("GRID", (0, 0), (-1, -1), 1, colors.black),
#             ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
#         ]))

#         doc.build([table])
#         return response

#     # ---------------- CSV ----------------
#     def generate_csv(self, visitors, filename):

#         response = HttpResponse(content_type="text/csv")
#         response["Content-Disposition"] = f'attachment; filename="{filename}.csv"'

#         writer = csv.writer(response)

#         writer.writerow([
#             "Visitor ID",
#             "Name",
#             "Mobile",
#             "Organization",
#             "Department",
#             "Host",
#             "Check-In"
#         ])

#         for v in visitors:
#             writer.writerow([
#                 v.visitor_id,
#                 v.name,
#                 v.mobile,
#                 v.org_id.org_name if v.org_id else "",
#                 v.department.department_name if v.department else "",
#                 v.host.username if v.host else "",
#                 v.check_in.strftime("%d-%m-%Y %H:%M") if v.check_in else "",
#             ])

#         return response

#     # ---------------- EXCEL ----------------
#     def generate_excel(self, visitors, filename):

#         workbook = Workbook()
#         sheet = workbook.active
#         sheet.title = "Visitors"

#         sheet.append([
#             "Visitor ID",
#             "Name",
#             "Mobile",
#             "Organization",
#             "Department",
#             "Host",
#             "Check-In"
#         ])

#         for v in visitors:
#             sheet.append([
#                 v.visitor_id,
#                 v.name,
#                 v.mobile,
#                 v.org_id.org_name if v.org_id else "",
#                 v.department.department_name if v.department else "",
#                 v.host.username if v.host else "",
#                 v.check_in.strftime("%d-%m-%Y %H:%M") if v.check_in else "",
#             ])

#         response = HttpResponse(
#             content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
#         )
#         response["Content-Disposition"] = f'attachment; filename="{filename}.xlsx"'

#         workbook.save(response)
#         return response


# class TodayPDFReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()

#         visitors = Visitor.objects.filter(
#             check_in__date=today
#         ).select_related("org_id", "department", "host")

#         return self.generate_pdf(visitors, "today_visitors_report")


# class TodayCSVReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()

#         visitors = Visitor.objects.filter(
#             check_in__date=today
#         ).select_related("org_id", "department", "host")

#         return self.generate_csv(visitors, "today_visitors_report")


# class TodayExcelReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()

#         visitors = Visitor.objects.filter(
#             check_in__date=today
#         ).select_related("org_id", "department", "host")

#         return self.generate_excel(visitors, "today_visitors_report")
    
# class WeekPDFReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()
#         start_of_week = today - timedelta(days=today.weekday())

#         visitors = Visitor.objects.filter(
#             check_in__date__gte=start_of_week,
#             check_in__date__lte=today
#         ).select_related("org_id", "department", "host")

#         return self.generate_pdf(visitors, "weekly_visitors_report")


# class WeekCSVReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()
#         start_of_week = today - timedelta(days=today.weekday())

#         visitors = Visitor.objects.filter(
#             check_in__date__gte=start_of_week,
#             check_in__date__lte=today
#         ).select_related("org_id", "department", "host")

#         return self.generate_csv(visitors, "weekly_visitors_report")


# class WeekExcelReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()
#         start_of_week = today - timedelta(days=today.weekday())

#         visitors = Visitor.objects.filter(
#             check_in__date__gte=start_of_week,
#             check_in__date__lte=today
#         ).select_related("org_id", "department", "host")

#         return self.generate_excel(visitors, "weekly_visitors_report")
# class MonthPDFReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()

#         visitors = Visitor.objects.filter(
#             check_in__year=today.year,
#             check_in__month=today.month
#         ).select_related("org_id", "department", "host")

#         return self.generate_pdf(visitors, "monthly_visitors_report")


# class MonthCSVReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()

#         visitors = Visitor.objects.filter(
#             check_in__year=today.year,
#             check_in__month=today.month
#         ).select_related("org_id", "department", "host")

#         return self.generate_csv(visitors, "monthly_visitors_report")


# class MonthExcelReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()

#         visitors = Visitor.objects.filter(
#             check_in__year=today.year,
#             check_in__month=today.month
#         ).select_related("org_id", "department", "host")

#         return self.generate_excel(visitors, "monthly_visitors_report")
# class YearPDFReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()

#         visitors = Visitor.objects.filter(
#             check_in__year=today.year
#         ).select_related("org_id", "department", "host")

#         return self.generate_pdf(visitors, "yearly_visitors_report")


# class YearCSVReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()

#         visitors = Visitor.objects.filter(
#             check_in__year=today.year
#         ).select_related("org_id", "department", "host")

#         return self.generate_csv(visitors, "yearly_visitors_report")


# class YearExcelReportAPIView(BaseVisitorReportAPIView):

#     def get(self, request):
#         today = timezone.localdate()

#         visitors = Visitor.objects.filter(
#             check_in__year=today.year
#         ).select_related("org_id", "department", "host")

#         return self.generate_excel(visitors, "yearly_visitors_report")



from datetime import timedelta
import csv

from django.http import HttpResponse
from django.utils import timezone
from rest_framework.views import APIView

from openpyxl import Workbook

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4

from .models import Visitor


class BaseVisitorReportAPIView(APIView):

    # ---------------- PDF ----------------
    def generate_pdf(self, visitors, filename):

        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{filename}.pdf"'

        doc = SimpleDocTemplate(response, pagesize=landscape(A4))

        data = [[
            "Visitor ID",
            "Name",
            "Email",
            "Mobile",
            "Host",
            "Purpose",
            "Registration Type",
            "Registration Channel",
            "Security Permission",
        ]]

        for v in visitors:
            data.append([
                v.visitor_id,
                v.name,
                v.email,
                v.mobile,
                v.host.username if v.host else "",
                v.purpose,
                v.registration_type,
                v.registration_channel,
                v.security_permission,
            ])

        table = Table(data)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ]))

        doc.build([table])
        return response

    # ---------------- CSV ----------------
    def generate_csv(self, visitors, filename):

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}.csv"'

        writer = csv.writer(response)

        writer.writerow([
            "Visitor ID",
            "Name",
            "Email",
            "Mobile",
            "Host",
            "Purpose",
            "Registration Type",
            "Registration Channel",
            "Security Permission",
        ])

        for v in visitors:
            writer.writerow([
                v.visitor_id,
                v.name,
                v.email,
                v.mobile,
                v.host.username if v.host else "",
                v.purpose,
                v.registration_type,
                v.registration_channel,
                v.security_permission,
            ])

        return response

    # ---------------- EXCEL ----------------
    def generate_excel(self, visitors, filename):

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Visitors"

        sheet.append([
            "Visitor ID",
            "Name",
            "Email",
            "Mobile",
            "Host",
            "Purpose",
            "Registration Type",
            "Registration Channel",
            "Security Permission",
        ])

        for v in visitors:
            sheet.append([
                v.visitor_id,
                v.name,
                v.email,
                v.mobile,
                v.host.username if v.host else "",
                v.purpose,
                v.registration_type,
                v.registration_channel,
                v.security_permission,
            ])

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = f'attachment; filename="{filename}.xlsx"'

        workbook.save(response)
        return response


# ---------------- TODAY REPORTS ----------------

class TodayPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            check_in__date=today
        ).select_related("host")

        return self.generate_pdf(visitors, "today_visitors_report")


class TodayCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            check_in__date=today
        ).select_related("host")

        return self.generate_csv(visitors, "today_visitors_report")


class TodayExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            check_in__date=today
        ).select_related("host")

        return self.generate_excel(visitors, "today_visitors_report")


# ---------------- WEEK REPORTS ----------------

class WeekPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()
        start_of_week = today - timedelta(days=today.weekday())

        visitors = Visitor.objects.filter(
            check_in__date__gte=start_of_week,
            check_in__date__lte=today
        ).select_related("host")

        return self.generate_pdf(visitors, "weekly_visitors_report")


class WeekCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()
        start_of_week = today - timedelta(days=today.weekday())

        visitors = Visitor.objects.filter(
            check_in__date__gte=start_of_week,
            check_in__date__lte=today
        ).select_related("host")

        return self.generate_csv(visitors, "weekly_visitors_report")


class WeekExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()
        start_of_week = today - timedelta(days=today.weekday())

        visitors = Visitor.objects.filter(
            check_in__date__gte=start_of_week,
            check_in__date__lte=today
        ).select_related("host")

        return self.generate_excel(visitors, "weekly_visitors_report")


# ---------------- MONTH REPORTS ----------------

class MonthPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            check_in__year=today.year,
            check_in__month=today.month
        ).select_related("host")

        return self.generate_pdf(visitors, "monthly_visitors_report")


class MonthCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            check_in__year=today.year,
            check_in__month=today.month
        ).select_related("host")

        return self.generate_csv(visitors, "monthly_visitors_report")


class MonthExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            check_in__year=today.year,
            check_in__month=today.month
        ).select_related("host")

        return self.generate_excel(visitors, "monthly_visitors_report")


# ---------------- YEAR REPORTS ----------------

class YearPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            check_in__year=today.year
        ).select_related("host")

        return self.generate_pdf(visitors, "yearly_visitors_report")


class YearCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            check_in__year=today.year
        ).select_related("host")

        return self.generate_csv(visitors, "yearly_visitors_report")


class YearExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            check_in__year=today.year
        ).select_related("host")

        return self.generate_excel(visitors, "yearly_visitors_report")