from django.urls import resolve, Resolver404

from .models import PageView


class PageViewMiddleware:
    EXCLUDED_PREFIXES = (
        "/dashboard/",
        "/admin/",
        "/cart/",
        "/checkout/",
        "/payment/",
        "/static/",
        "/media/",
    )

    PRODUCT_URLS = {
        "products_list",
        "category_product",
        "product_detail",
    }

    ARTICLE_URLS = {
        "articles_list",
        "article_detail",
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.method != "GET" or response.status_code != 200:
            return response

        if request.path.startswith(self.EXCLUDED_PREFIXES):
            return response

        if request.user.is_authenticated and request.user.is_staff:
            return response

        try:
            match = resolve(request.path_info)
        except Resolver404:
            return response

        if match.url_name in self.PRODUCT_URLS:
            page_type = PageView.PageType.PRODUCTS
        elif match.url_name in self.ARTICLE_URLS:
            page_type = PageView.PageType.ARTICLES
        else:
            page_type = PageView.PageType.GENERAL

        PageView.objects.create(
            page_type=page_type,
            path=request.path[:500],
        )

        return response
