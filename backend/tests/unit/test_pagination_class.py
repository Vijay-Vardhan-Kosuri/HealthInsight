"""Unit tests for StandardResultsSetPagination."""
from common.pagination import StandardResultsSetPagination
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory


def test_standard_pagination_formats_metadata():
    factory = APIRequestFactory()
    req = Request(factory.get("/api/patients/?page=1&page_size=2"))
    paginator = StandardResultsSetPagination()
    page = paginator.paginate_queryset([1, 2, 3, 4, 5], req)
    res = paginator.get_paginated_response(page)
    assert res.data["count"] == 5
    assert res.data["total_pages"] == 3
    assert res.data["current_page"] == 1
    assert res.data["results"] == [1, 2]
