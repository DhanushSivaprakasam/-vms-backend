from math import ceil

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class CustomPagination(PageNumberPagination):

    # Default records per page
    page_size = 10

    # Allow client to change page size
    page_size_query_param = "page_size"

    # Maximum records per page
    max_page_size = 100

    def get_paginated_response(self, data):
        total_records = self.page.paginator.count
        page_size = self.get_page_size(self.request)

        return Response({
            "success": True,
            "message": "Data fetched successfully.",

            "pagination": {
                "count": total_records,
                "page_size": page_size,
                "current_page": self.page.number,
                "total_pages": ceil(total_records / page_size) if page_size else 1,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
            },

            "results": data
        })