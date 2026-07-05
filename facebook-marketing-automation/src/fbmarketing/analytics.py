"""سحب إحصائيات الصفحة والمنشورات وإنشاء تقارير.

يعتمد على Page Insights الرسمية: `/{page-id}/insights` و `/{post-id}/insights`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from .client import FacebookClient

# مقاييس شائعة على مستوى الصفحة (متوافقة مع Graph API v19)
DEFAULT_PAGE_METRICS = [
    "page_impressions",
    "page_post_engagements",
    "page_fans",
    "page_views_total",
]


@dataclass
class PageReport:
    page_name: str
    period_start: date
    period_end: date
    metrics: dict[str, float] = field(default_factory=dict)

    def to_text(self) -> str:
        lines = [
            f"تقرير صفحة: {self.page_name}",
            f"الفترة: {self.period_start} → {self.period_end}",
            "-" * 40,
        ]
        labels = {
            "page_impressions": "مرات الظهور",
            "page_post_engagements": "التفاعل مع المنشورات",
            "page_fans": "إجمالي المتابعين",
            "page_views_total": "زيارات الصفحة",
        }
        for key, value in self.metrics.items():
            lines.append(f"{labels.get(key, key):.<30} {value:,.0f}")
        return "\n".join(lines)


class Analytics:
    def __init__(self, client: FacebookClient | None = None):
        self.client = client or FacebookClient()
        self.page_id = self.client.settings.page_id

    def page_report(self, *, days: int = 7,
                    metrics: list[str] | None = None) -> PageReport:
        """يبني تقريرًا لأداء الصفحة خلال آخر عدد من الأيام."""
        metrics = metrics or DEFAULT_PAGE_METRICS
        end = date.today()
        start = end - timedelta(days=days)

        result = self.client.get(
            f"{self.page_id}/insights",
            metric=",".join(metrics),
            since=start.isoformat(),
            until=end.isoformat(),
            period="day",
        )

        totals: dict[str, float] = {}
        for entry in result.get("data", []):
            name = entry.get("name", "")
            values = entry.get("values", [])
            if name in ("page_fans",):
                # المقاييس التراكمية: نأخذ آخر قيمة
                totals[name] = float(values[-1]["value"]) if values else 0.0
            else:
                totals[name] = float(sum(v.get("value", 0) or 0 for v in values))

        page = self.client.whoami()
        return PageReport(
            page_name=page.get("name", self.page_id),
            period_start=start,
            period_end=end,
            metrics=totals,
        )

    def top_posts(self, *, limit: int = 5) -> list[dict]:
        """يعيد أفضل المنشورات حسب التفاعل."""
        posts = []
        for post in self.client.paginate(
            f"{self.page_id}/posts",
            fields="id,message,created_time,shares,"
            "reactions.summary(true).limit(0),comments.summary(true).limit(0)",
            limit=25,
        ):
            reactions = post.get("reactions", {}).get("summary", {}).get("total_count", 0)
            comments = post.get("comments", {}).get("summary", {}).get("total_count", 0)
            shares = post.get("shares", {}).get("count", 0)
            posts.append(
                {
                    "id": post.get("id"),
                    "message": (post.get("message", "") or "")[:60],
                    "created_time": post.get("created_time"),
                    "engagement": reactions + comments + shares,
                    "reactions": reactions,
                    "comments": comments,
                    "shares": shares,
                }
            )
            if len(posts) >= 50:
                break

        posts.sort(key=lambda p: p["engagement"], reverse=True)
        return posts[:limit]
