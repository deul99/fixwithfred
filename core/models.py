from django.db import models

class ServiceType(models.TextChoices):
    IKEA_INSTALL = "IKEA_INSTALL", "IKEA Installation / Purchase Assist"
    DRYWALL = "DRYWALL", "Drywall Repair"
    LIGHT_PLUMBING = "LIGHT_PLUMBING", "Light Plumbing"
    SILICONE = "SILICONE", "Silicone Work"
    MOVING_PREP = "MOVING_PREP", "Moving Pre-work"

class QuoteRequest(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

    # Mandatory
    phone = models.CharField(max_length=30)
    pin_code = models.CharField(max_length=10)  # PIN 번호
    service_type = models.CharField(max_length=30, choices=ServiceType.choices)

    # Optional but useful
    name = models.CharField(max_length=100, blank=True)
    address = models.CharField(max_length=255, blank=True)
    details = models.TextField(blank=True)

    # IKEA only fields (shown only when service_type == IKEA_INSTALL)
    ikea_product_name = models.CharField(max_length=200, blank=True)
    ikea_product_url = models.URLField(blank=True)

    # 관리 상태
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"[{self.created_at:%Y-%m-%d}] {self.service_type} / {self.phone}"

class RecentJob(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

    title = models.CharField(max_length=150)
    location = models.CharField(max_length=120, blank=True)  # ex) Langley
    service_type = models.CharField(max_length=30, choices=ServiceType.choices, blank=True)

    # YouTube Shorts link (or any youtube link)
    youtube_url = models.URLField()
    description = models.TextField(blank=True)

    # 썸네일을 직접 저장하고 싶으면 image field로 확장 가능
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return self.title
