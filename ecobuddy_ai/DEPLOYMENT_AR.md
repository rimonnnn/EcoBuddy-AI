# دليل تشغيل ورفع EcoBuddy AI بالعربي

## 1) الملفات المطلوبة

- `app.py`
- `requirements.txt`
- `README.md`
- `.streamlit/config.toml` (إعدادات شكل اختيارية)

## 2) التجربة محليًا (اختياري)

```bash
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

أنشئ الملف `.streamlit/secrets.toml` داخل المشروع، وضع فيه:

```toml
GEMINI_API_KEY = "ضع_مفتاح_Gemini_هنا"
GEMINI_MODEL = "gemini-3.8-flash"
```

ثم شغّل:

```bash
streamlit run app.py
```

## 3) الرفع على GitHub

1. أنشئ Repository جديد باسم `ecobuddy-ai`.
2. اجعله Public أو Private حسب الحاجة (تحقق من صلاحيات حساب Streamlit إذا كان Private).
3. ارفع محتويات المجلد، وليس المجلد كعنصر واحد.
4. لا ترفع `.streamlit/secrets.toml` أبدًا. ملف `.gitignore` يمنع ذلك.
5. ارفع `app.py` و`requirements.txt` و`README.md` ومجلد `.streamlit` الذي يحتوي `config.toml`.

## 4) النشر على Streamlit Community Cloud

1. افتح https://share.streamlit.io/ وسجّل الدخول باستخدام GitHub.
2. اختر Create app.
3. اختر Repository: `ecobuddy-ai`.
4. Branch: `main`.
5. Main file path: `app.py`.
6. افتح Advanced settings أو إعداد Secrets قبل النشر، بحسب الشاشة الظاهرة.
7. أضف الأسرار التالية بصيغة TOML:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GEMINI_MODEL = "gemini-3.8-flash"
```

8. اضغط Save ثم Deploy.

إذا كان التطبيق منشورًا بالفعل، أضف القيم من Manage app → Settings → Secrets ثم Save؛ سيعيد Streamlit تشغيل التطبيق.

## 5) اختبار المتطلبات

- **System Prompt:** اسأل بالعربية عن خطة تقليل النفايات وراقب أسلوب المساعد العملي وغير الحُكمي.
- **Memory:** أخبره بميزانيتك أو نوع منزلك، ثم اسأله عنها في الرسالة التالية داخل نفس المحادثة.
- **Streaming:** اطلب خطة أسبوعية مفصلة ولاحظ ظهور النص تدريجيًا.
- **New Conversation:** ابدأ محادثة جديدة واسأله عن المعلومة التي أخبرته بها سابقًا؛ يجب ألا يتذكرها.

## ملاحظات

- لا تشارك Gemini API Key مع أحد، ولا تضعه في GitHub.
- Gemini قد يرجع 503 عند ارتفاع الضغط أو 429 عند تجاوز حدود الاستخدام؛ هذه أخطاء من مزود النموذج وليست بالضرورة مشكلة في Streamlit.
- Memory موجودة في جلسة Streamlit الحالية فقط؛ لا توجد Chat History دائمة أو قاعدة بيانات.
- قواعد إعادة التدوير تختلف حسب المدينة، لذلك يطلب المساعد الموقع قبل إعطاء تعليمات محلية محددة.
