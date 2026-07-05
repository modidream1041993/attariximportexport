# Facebook Marketing Automation Toolkit

مجموعة أدوات **مشروعة بالكامل** لأتمتة التسويق على فيسبوك باستخدام الواجهات الرسمية
من Meta: **Graph API** و **Marketing API**.

> ⚠️ هذا المشروع يعمل فقط على **صفحاتك وحساباتك الإعلانية الخاصة** التي تملك صلاحية
> إدارتها. لا يقوم بإنشاء حسابات، ولا يتجاوز أنظمة الحماية، ولا يخالف شروط استخدام Meta.

## المميزات

| الوحدة | الوظيفة |
| --- | --- |
| `scheduler` | جدولة ونشر المنشورات (نص / صورة / رابط) على صفحتك |
| `auto_reply` | رد تلقائي على التعليقات ورسائل Messenger حسب كلمات مفتاحية |
| `analytics` | سحب إحصائيات الصفحة والمنشورات وإنشاء تقارير |
| `ads` | إدارة الحملات الإعلانية عبر Marketing API |
| `leads` | سحب بيانات نماذج العملاء (Lead Ads) وحفظها |

## المتطلبات

- Python 3.9+
- صفحة فيسبوك (Facebook Page) تملك إدارتها
- تطبيق مطوّر (Facebook Developer App) و Access Token

## التثبيت

```bash
git clone <repo-url>
cd facebook-marketing-automation
python -m venv venv
source venv/bin/activate        # على ويندوز: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # ثم املأ القيم داخل .env
```

## الحصول على Access Token (خطوات مختصرة)

1. ادخل [developers.facebook.com](https://developers.facebook.com) وسجّل كمطوّر.
2. أنشئ تطبيقًا جديدًا من نوع **Business**.
3. أضف منتج **Facebook Login** و **Pages API**.
4. من [Graph API Explorer](https://developers.facebook.com/tools/explorer) اختر تطبيقك،
   واطلب الصلاحيات: `pages_manage_posts`, `pages_read_engagement`,
   `pages_manage_engagement`, `pages_messaging`, `read_insights`.
5. انسخ الـ **Page Access Token** وضعه في ملف `.env`.

> نصيحة: حوّل الـ token لـ **Long-Lived Token** حتى لا ينتهي بسرعة —
> راجع `docs/access_token.md`.

## أمثلة الاستخدام

```bash
# نشر منشور نصي فورًا
python -m examples.publish_now --message "عرض اليوم: خصم ٢٠٪ 🎉"

# جدولة منشور بصورة
python -m examples.schedule_post --message "منتج جديد" --image ./ad.jpg --at "2026-07-10 18:00"

# تقرير أداء الأسبوع الماضي
python -m examples.weekly_report

# تشغيل بوت الرد التلقائي على الرسائل (Webhook)
python -m examples.run_autoreply_server
```

## هيكل المشروع

```
facebook-marketing-automation/
├── src/fbmarketing/
│   ├── client.py         # عميل Graph API الأساسي
│   ├── scheduler.py      # نشر وجدولة المنشورات
│   ├── auto_reply.py     # الرد التلقائي
│   ├── analytics.py      # التحليلات والتقارير
│   ├── ads.py            # الحملات الإعلانية
│   └── leads.py          # العملاء المحتملون
├── examples/             # سكربتات جاهزة للتشغيل
├── docs/                 # شرح إضافي
├── tests/
├── requirements.txt
└── .env.example
```

## سياسة الاستخدام العادل

استخدم هذه الأدوات ضمن [شروط منصّة Meta](https://developers.facebook.com/terms/)
واحترم حدود المعدّل (Rate Limits). المشروع مخصّص لأصحاب الصفحات والمسوّقين لإدارة
محتواهم الخاص بكفاءة.

## الترخيص

MIT
