

from datetime import timedelta
import csv

from django.http import HttpResponse
from django.utils import timezone

from rest_framework.views import APIView

from openpyxl import Workbook

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
)
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4

from .models import Visitor


class BaseVisitorReportAPIView(APIView):

    def generate_pdf(self, visitors, filename):

        response = HttpResponse(
            content_type="application/pdf"
        )

        response["Content-Disposition"] = (
            f'attachment; filename="{filename}.pdf"'
        )

        doc = SimpleDocTemplate(
            response,
            pagesize=landscape(A4)
        )

        data = [[
            "Visitor ID",
            "Name",
            "Mobile",
            "Organization",
            "To Meet",
            "Date"
           
        ]]

        for visitor in visitors:

            data.append([
                visitor.visitor_id,
                visitor.name,
                visitor.mobile_number,
                visitor.org.org_name if visitor.org else "",
                str(visitor.to_meet) if visitor.to_meet else "",
               
              
                visitor.date.strftime("%d-%m-%Y")
                if visitor.date else "",
                
             
            ])

        table = Table(data)

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ]))

        doc.build([table])

        return response

    def generate_csv(self, visitors, filename):

        response = HttpResponse(
            content_type="text/csv"
        )

        response["Content-Disposition"] = (
            f'attachment; filename="{filename}.csv"'
        )

        writer = csv.writer(response)

        writer.writerow([
            "Visitor ID",
            "Name",
            "Mobile",
            "Organization",
            "To Meet",
             "Date"
          
        ])

        for visitor in visitors:

            writer.writerow([
                visitor.visitor_id,
                visitor.name,
                visitor.mobile_number,
                visitor.org.org_name if visitor.org else "",
                str(visitor.to_meet) if visitor.to_meet else "",
                visitor.address or "",
               
                visitor.date.strftime("%d-%m-%Y")
                if visitor.date else "",
               
            ])

        return response

    def generate_excel(self, visitors, filename):

        workbook = Workbook()

        sheet = workbook.active
        sheet.title = "Visitors"

        sheet.append([
            "Visitor ID",
            "Name",
            "Mobile",
            "Organization",
            "To Meet",
            "Address",
    
            "Date"
            
        ])

        for visitor in visitors:

            sheet.append([
                visitor.visitor_id,
                visitor.name,
                visitor.mobile_number,
                visitor.org.org_name if visitor.org else "",
                str(visitor.to_meet) if visitor.to_meet else "",
                visitor.address or "",
                            visitor.date.strftime("%d-%m-%Y")
                if visitor.date else "",
             
            ])

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        response["Content-Disposition"] = (
            f'attachment; filename="{filename}.xlsx"'
        )

        workbook.save(response)

        return response


# ---------------- TODAY ----------------

class TodayPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            date__date=today
        ).select_related("org", "to_meet")

        return self.generate_pdf(
            visitors,
            "today_visitors_report"
        )


class TodayCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            date__date=today
        ).select_related("org", "to_meet")

        return self.generate_csv(
            visitors,
            "today_visitors_report"
        )


class TodayExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            date__date=today
        ).select_related("org", "to_meet")

        return self.generate_excel(
            visitors,
            "today_visitors_report"
        )


# ---------------- WEEK ----------------

class WeekPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        start_of_week = today - timedelta(
            days=today.weekday()
        )

        visitors = Visitor.objects.filter(
            date__date__gte=start_of_week,
            date__date__lte=today
        ).select_related("org", "to_meet")

        return self.generate_pdf(
            visitors,
            "weekly_visitors_report"
        )


class WeekCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        start_of_week = today - timedelta(
            days=today.weekday()
        )

        visitors = Visitor.objects.filter(
            date__date__gte=start_of_week,
            date__date__lte=today
        ).select_related("org", "to_meet")

        return self.generate_csv(
            visitors,
            "weekly_visitors_report"
        )


class WeekExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):
        today = timezone.localdate()

        start_of_week = today - timedelta(
            days=today.weekday()
        )

        visitors = Visitor.objects.filter(
            date__date__gte=start_of_week,
            date__date__lte=today
        ).select_related("org", "to_meet")

        return self.generate_excel(
            visitors,
            "weekly_visitors_report"
        )


# MONTH and YEAR classes follow the same pattern as above.
class MonthPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):

        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            date__year=today.year,
            date__month=today.month
        ).select_related("org", "to_meet")

        return self.generate_pdf(
            visitors,
            "monthly_visitors_report"
        )


class MonthCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):

        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            date__year=today.year,
            date__month=today.month
        ).select_related("org", "to_meet")

        return self.generate_csv(
            visitors,
            "monthly_visitors_report"
        )


class MonthExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):

        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            date__year=today.year,
            date__month=today.month
        ).select_related("org", "to_meet")

        return self.generate_excel(
            visitors,
            "monthly_visitors_report"
        )
    
class YearPDFReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):

        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            date__year=today.year
        ).select_related("org", "to_meet")

        return self.generate_pdf(
            visitors,
            "yearly_visitors_report"
        )


class YearCSVReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):

        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            date__year=today.year
        ).select_related("org", "to_meet")

        return self.generate_csv(
            visitors,
            "yearly_visitors_report"
        )


class YearExcelReportAPIView(BaseVisitorReportAPIView):

    def get(self, request):

        today = timezone.localdate()

        visitors = Visitor.objects.filter(
            date__year=today.year
        ).select_related("org", "to_meet")

        return self.generate_excel(
            visitors,
            "yearly_visitors_report"
        )
    
