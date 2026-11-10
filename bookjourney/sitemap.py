from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    protocol = "https"
    changefreq = "monthly"

    def items(self):
        return [
            "books:index",
            "books:view_all_books",
            "books:about",
        ]

    def location(self, item):
        return reverse(item)
