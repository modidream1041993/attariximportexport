"""Facebook Marketing Automation Toolkit.

أدوات مشروعة لأتمتة إدارة صفحتك على فيسبوك عبر واجهات Meta الرسمية.
"""

from .client import FacebookClient, FacebookAPIError

__version__ = "0.1.0"
__all__ = ["FacebookClient", "FacebookAPIError"]
