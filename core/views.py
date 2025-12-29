import re
from urllib.parse import urlparse

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.http import require_http_methods

from .models import QuoteRequest, RecentJob, ServiceType


def _extract_youtube_id(url: str) -> str | None:
    """
    Supports:
    - https://www.youtube.com/shorts/VIDEOID
    - https://youtu.be/VIDEOID
    - https://www.youtube.com/watch?v=VIDEOID
    """
    try:
        u = urlparse(url)
        if "youtu.be" in u.netloc:
            return u.path.strip("/")

        if "youtube.com" in u.netloc:
            # /shorts/ID
            m = re.match(r"^/shorts/([^/]+)", u.path)
            if m:
                return m.group(1)
            # watch?v=ID
            if u.path == "/watch":
                qs = dict([p.split("=", 1) for p in u.query.split("&") if "=" in p])
                return qs.get("v")
    except Exception:
        return None
    return None


def home(request: HttpRequest) -> HttpResponse:
    services = [
        {"key": ServiceType.IKEA_INSTALL, "title": "IKEA Installation / Purchase Assist", "desc": "PAX, sofa, rack, big furniture, disassembly/reassembly"},
        {"key": ServiceType.DRYWALL, "title": "Drywall Repair", "desc": "Small holes, patches, touch-ups"},
        {"key": ServiceType.LIGHT_PLUMBING, "title": "Light Plumbing", "desc": "Basic fixes, fixture replacements (non-permit work only)"},
        {"key": ServiceType.SILICONE, "title": "Silicone Work", "desc": "Bathroom/kitchen caulking refresh"},
        {"key": ServiceType.MOVING_PREP, "title": "Moving Pre-work", "desc": "Pre-move disassembly, wall prep, mounting removal"},
    ]
    return render(request, "core/home.html", {"services": services})


@require_http_methods(["GET", "POST"])
def quote_create(request: HttpRequest) -> HttpResponse:
    services = ServiceType.choices

    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
        pin_code = request.POST.get("pin_code", "").strip()
        service_type = request.POST.get("service_type", "").strip()

        name = request.POST.get("name", "").strip()
        address = request.POST.get("address", "").strip()
        details = request.POST.get("details", "").strip()

        ikea_product_name = request.POST.get("ikea_product_name", "").strip()
        ikea_product_url = request.POST.get("ikea_product_url", "").strip()

        # Mandatory validations
        errors = []
        if not phone:
            errors.append("Phone is required.")
        if not pin_code:
            errors.append("PIN code is required.")
        if not service_type:
            errors.append("Service selection is required.")

        # IKEA-related extra validation (optional: make name/url mandatory when IKEA)
        if service_type == ServiceType.IKEA_INSTALL:
            # 요구사항: "IKEA 제품명/링크는 IKEA 관련 서비스를 선택했을 때 나오게"
            # -> UI만 노출, 필수 여부는 선택. 원하시면 여기서 필수로 바꿀 수 있어요.
            pass

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, "core/quote_create.html", {"services": services, "posted": request.POST})

        QuoteRequest.objects.create(
            phone=phone,
            pin_code=pin_code,
            service_type=service_type,
            name=name,
            address=address,
            details=details,
            ikea_product_name=ikea_product_name if service_type == ServiceType.IKEA_INSTALL else "",
            ikea_product_url=ikea_product_url if service_type == ServiceType.IKEA_INSTALL else "",
        )

        # “관리자에게 알림”은 2가지 방법이 실용적:
        # 1) 이메일(SMTP) 보내기  2) 텔레그램/슬랙 웹훅
        # 여기선 구현을 가볍게 유지하기 위해 DB 저장 + 관리자 페이지 확인 구조로 두고,
        # 원하시면 이메일/텔레그램 알림 코드를 추가해드릴게요.

        messages.success(request, "Quote request submitted. Thank you!")
        return redirect("core:quote_list")

    return render(request, "core/quote_create.html", {"services": services})


def quote_list(request: HttpRequest) -> HttpResponse:
    # 핸디맨 사이트이므로 “공개 게시판”이 싫다면:
    # - PIN+전화로 본인 것만 조회하도록 바꾸는 게 안전합니다.
    # 지금은 “게시판처럼 과거 내용이 남아 있어야”라는 요구대로 “전체 목록” 형태로 구현.
    quotes = QuoteRequest.objects.all().order_by("-created_at")[:200]
    return render(request, "core/quote_list.html", {"quotes": quotes})


def recent_jobs(request: HttpRequest) -> HttpResponse:
    jobs = RecentJob.objects.filter(is_published=True).order_by("-created_at")[:60]

    job_cards = []
    for j in jobs:
        vid = _extract_youtube_id(j.youtube_url) or ""
        thumb = f"https://img.youtube.com/vi/{vid}/hqdefault.jpg" if vid else ""
        job_cards.append({"job": j, "thumb": thumb, "video_id": vid})

    return render(request, "core/recent_jobs.html", {"job_cards": job_cards})
