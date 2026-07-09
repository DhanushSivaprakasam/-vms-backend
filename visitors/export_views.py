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
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

from django.http import HttpResponse
from django.utils import timezone
from rest_framework.views import APIView

from openpyxl import Workbook

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4

from .models import Visitor


class BaseVisitorReportAPIView(APIView):

    # ---------------- PAGINATION ----------------
    # Default and max page size protect the server from someone requesting
    # a report for an org with 100k+ visitors in a single response.
    DEFAULT_PAGE_SIZE = 100
    MAX_PAGE_SIZE = 1000

    def paginate_queryset(self, request, visitors):
      
        try:
            page = int(request.query_params.get("page", 1))
        except (TypeError, ValueError):
            page = 1

        try:
            page_size = int(
                request.query_params.get("page_size", self.DEFAULT_PAGE_SIZE)
            )
        except (TypeError, ValueError):
            page_size = self.DEFAULT_PAGE_SIZE

        page = max(page, 1)
        page_size = min(max(page_size, 1), self.MAX_PAGE_SIZE)

        total_count = visitors.count()
        start = (page - 1) * page_size
        end = start + page_size

        page_qs = visitors[start:end]

        total_pages = (total_count + page_size - 1) // page_size if total_count else 1

        meta = {
            "page": page,
            "page_size": page_size,
            "total_count": total_count,
            "total_pages": total_pages,
        }

        return page_qs, meta

    # ---------------- PDF ----------------
    def generate_pdf(self, visitors, filename, meta=None):

        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{filename}.pdf"'
        if meta:
            response["X-Page"] = str(meta["page"])
            response["X-Page-Size"] = str(meta["page_size"])
            response["X-Total-Count"] = str(meta["total_count"])
            response["X-Total-Pages"] = str(meta["total_pages"])

        doc = SimpleDocTemplate(
            response,
            pagesize=landscape(A4),
            leftMargin=20,
            rightMargin=20,
            topMargin=20,
            bottomMargin=20,
        )

        styles = getSampleStyleSheet()

        cell_style = styles["BodyText"]
        cell_style.fontName = "Helvetica"
        cell_style.fontSize = 7
        cell_style.leading = 9

        header_style = styles["BodyText"].clone("header")
        header_style.fontName = "Helvetica-Bold"
        header_style.fontSize = 8
        header_style.leading = 10

        headers = [
            "Visitor ID",
            "Name",
            "Email",
            "Mobile",
            "Host",
            "Purpose",
            "Registration Type",
            "Registration Channel",
            "Security Permission",
        ]

        data = [[Paragraph(header, header_style) for header in headers]]

        for visitor in visitors:
            data.append([
                Paragraph(str(visitor.visitor_id), cell_style),
                Paragraph(visitor.name or "", cell_style),
                Paragraph(visitor.email or "", cell_style),
                Paragraph(visitor.mobile or "", cell_style),
                Paragraph(
                    f"{visitor.host.first_name} {visitor.host.last_name}".strip()
                    if visitor.host else "",
                    cell_style,
                ),
                Paragraph(visitor.purpose or "", cell_style),
                Paragraph(visitor.registration_type or "", cell_style),
                Paragraph(visitor.registration_channel or "", cell_style),
                Paragraph(visitor.security_permission or "", cell_style),
            ])

        table = Table(
            data,
            colWidths=[55, 85, 120, 65, 110, 95, 90, 100, 80],
            repeatRows=1,
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))

        doc.build([table])
        return response

    # ---------------- CSV ----------------
    def generate_csv(self, visitors, filename, meta=None):

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}.csv"'
        if meta:
            response["X-Page"] = str(meta["page"])
            response["X-Page-Size"] = str(meta["page_size"])
            response["X-Total-Count"] = str(meta["total_count"])
            response["X-Total-Pages"] = str(meta["total_pages"])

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
                f"{v.host.first_name} {v.host.last_name}".strip() if v.host else "",
                v.purpose,
                v.registration_type,
                v.registration_channel,
                v.security_permission,
            ])

        return response

    # ---------------- EXCEL ----------------
    def generate_excel(self, visitors, filename, meta=None):

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Visitors"

        if meta:
            info_sheet = workbook.create_sheet("Report Info")
            info_sheet.append(["Page", meta["page"]])
            info_sheet.append(["Page Size", meta["page_size"]])
            info_sheet.append(["Total Records", meta["total_count"]])
            info_sheet.append(["Total Pages", meta["total_pages"]])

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
                f"{v.host.first_name} {v.host.last_name}".strip() if v.host else "",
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

    # ---------------- shared entry point ----------------
    def get_paginated_visitors(self, request, base_queryset):
        """
        Applies pagination on top of whatever date-range queryset the
        subclass already built (today/week/month/year), and returns
        (page_of_visitors, meta) ready to hand to generate_pdf/csv/excel.
        """
        return self.paginate_queryset(request, base_queryset)

# ---------------- TODAY REPORTS ----------------

class TodayPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            created_at__date=today
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_pdf(page_visitors, "today_visitors_report", meta)


class TodayCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            created_at__date=today
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_csv(page_visitors, "today_visitors_report", meta)


class TodayExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            created_at__date=today
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_excel(page_visitors, "today_visitors_report", meta)


# ---------------- WEEK REPORTS ----------------

class WeekPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()
        start_of_week = today - timedelta(days=today.weekday())

        visitors = Visitor.objects.filter(
            created_at__date__gte=start_of_week,
            created_at__date__lte=today
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_pdf(page_visitors, "weekly_visitors_report", meta)


class WeekCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()
        start_of_week = today - timedelta(days=today.weekday())

        visitors = Visitor.objects.filter(
            created_at__date__gte=start_of_week,
            created_at__date__lte=today
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_csv(page_visitors, "weekly_visitors_report", meta)


class WeekExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()
        start_of_week = today - timedelta(days=today.weekday())

        visitors = Visitor.objects.filter(
            created_at__date__gte=start_of_week,
            created_at__date__lte=today
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_excel(page_visitors, "weekly_visitors_report", meta)


# ---------------- MONTH REPORTS ----------------

class MonthPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            created_at__year=today.year,
            created_at__month=today.month
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_pdf(page_visitors, "monthly_visitors_report", meta)


class MonthCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            created_at__year=today.year,
            created_at__month=today.month
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_csv(page_visitors, "monthly_visitors_report", meta)


class MonthExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            created_at__year=today.year,
            created_at__month=today.month
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_excel(page_visitors, "monthly_visitors_report", meta)


# ---------------- YEAR REPORTS ----------------

class YearPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            created_at__year=today.year
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_pdf(page_visitors, "yearly_visitors_report", meta)


class YearCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            created_at__year=today.year
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_csv(page_visitors, "yearly_visitors_report", meta)


class YearExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            created_at__year=today.year
        ).select_related("host").order_by("visitor_id")

        page_visitors, meta = self.get_paginated_visitors(request, visitors)
        return self.generate_excel(page_visitors, "yearly_visitors_report", meta)
