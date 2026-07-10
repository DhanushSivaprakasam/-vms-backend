from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class VisitorPagination(PageNumberPagination):
    page_size = 10
    page_query_param = "page"
    page_size_query_param = "size"

    def get_page_size(self, request):
        if self.page_size_query_param:
            try:
                size_str = request.query_params.get(
                    self.page_size_query_param, self.page_size
                )
                size = int(size_str)
                if size > 0:
                    return size
            except (KeyError, ValueError, TypeError):
                pass
        return self.page_size

    def paginate_queryset(self, queryset, request, view=None):
        page_size = self.get_page_size(request)
        if not page_size:
            return None

        paginator = self.django_paginator_class(queryset, page_size)
        page_param = request.query_params.get(self.page_query_param, 1)
        try:
            page_number = int(page_param)
            if page_number < 1:
                page_number = 1
        except (TypeError, ValueError):
            page_number = 1

        self.custom_total_pages = paginator.num_pages
        self.custom_page_number = page_number
        self.custom_total_data = paginator.count
        self.custom_size = page_size

        if page_number > paginator.num_pages:
            self.page = []
            return []

        try:
            self.page = paginator.page(page_number)
            return list(self.page)
        except Exception:
            self.page = []
            return []

    def get_paginated_response(self, data):
        return Response(
            {
                "total_pages": getattr(self, "custom_total_pages", 1),
                "page_number": getattr(self, "custom_page_number", 1),
                "total_data": getattr(self, "custom_total_data", 0),
                "current_data": len(data),
                "size": getattr(self, "custom_size", self.page_size),
                "results": data,
            }
        )

    def get_paginated_response_schema(self, schema):
        return {
            "type": "object",
            "properties": {
                "total_pages": {
                    "type": "integer",
                    "example": 15,
                },
                "page_number": {
                    "type": "integer",
                    "example": 2,
                },
                "total_data": {
                    "type": "integer",
                    "example": 145,
                },
                "current_data": {
                    "type": "integer",
                    "example": 10,
                },
                "size": {
                    "type": "integer",
                    "example": 10,
                },
                "results": schema,
            },
        }
