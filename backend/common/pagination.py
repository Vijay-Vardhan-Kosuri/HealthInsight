"""Standardized pagination classes for HealthInsight REST APIs."""
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardResultsSetPagination(PageNumberPagination):
    """Default pagination returning count, next, previous, page, total_pages, and results."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 200

    def get_paginated_response(self, data: list) -> Response:
        assert self.page is not None
        page_size = self.get_page_size(self.request) if self.request else self.page_size
        return Response(
            {
                "count": self.page.paginator.count,
                "total_pages": self.page.paginator.num_pages,
                "current_page": self.page.number,
                "page_size": page_size,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            }
        )


class LargeResultsSetPagination(StandardResultsSetPagination):
    """Larger page size for analytical datasets and audit logs."""

    page_size = 50
    max_page_size = 500
