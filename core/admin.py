from django.contrib import admin
from .models import QuoteRequest, RecentJob

@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = ("created_at", "service_type", "phone", "is_resolved")
    list_filter = ("service_type", "is_resolved", "created_at")
    search_fields = ("phone", "name", "details", "ikea_product_name", "ikea_product_url")
    ordering = ("-created_at",)

@admin.register(RecentJob)
class RecentJobAdmin(admin.ModelAdmin):
    list_display = ("created_at", "title", "location", "is_published")
    list_filter = ("is_published", "created_at")
    search_fields = ("title", "location", "description", "youtube_url")
    ordering = ("-created_at",)
