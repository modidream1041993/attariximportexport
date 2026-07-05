# الحصول على Access Token طويل الأمد

الـ Page Access Token الافتراضي من Graph API Explorer ينتهي خلال ساعة تقريبًا.
لأتمتة تعمل باستمرار، حوّله إلى **توكن طويل الأمد** (يدوم ~60 يومًا، وتوكن الصفحة
الناتج منه لا ينتهي عادةً).

## الخطوات

1. **احصل على User Token قصير الأمد** من
   [Graph API Explorer](https://developers.facebook.com/tools/explorer)
   مع الصلاحيات المطلوبة.

2. **بدّله بتوكن مستخدم طويل الأمد:**

   ```
   GET https://graph.facebook.com/v19.0/oauth/access_token
       ?grant_type=fb_exchange_token
       &client_id={app-id}
       &client_secret={app-secret}
       &fb_exchange_token={short-lived-user-token}
   ```

3. **احصل على Page Token دائم** باستخدام توكن المستخدم طويل الأمد:

   ```
   GET https://graph.facebook.com/v19.0/{page-id}?fields=access_token
       &access_token={long-lived-user-token}
   ```

   القيمة الراجعة في حقل `access_token` هي توكن الصفحة — ضعها في
   `FB_PAGE_ACCESS_TOKEN` داخل `.env`.

## الصلاحيات المطلوبة حسب الوظيفة

| الوظيفة | الصلاحيات |
| --- | --- |
| نشر وجدولة | `pages_manage_posts` |
| قراءة التفاعل | `pages_read_engagement` |
| الرد على التعليقات | `pages_manage_engagement` |
| رسائل Messenger | `pages_messaging` |
| التحليلات | `read_insights` |
| الإعلانات | `ads_management`, `ads_read` |
| العملاء المحتملون | `leads_retrieval`, `pages_manage_ads` |

## أمان التوكن

- لا تضع التوكن في الكود مباشرةً — استخدم `.env` (المحمي في `.gitignore`).
- لا تشارك التوكن مع أحد؛ من يملكه يتحكم في صفحتك.
- عند التسريب، أعد إنشاءه فورًا من إعدادات التطبيق.
