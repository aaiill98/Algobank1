# نشر الداشبورد كرابط (Streamlit Community Cloud، مجاني)

1. أنشئ حساب GitHub (github.com) ثم repository جديد باسم `algobank-dashboard` (يفضل Public).
2. ارفع كل محتوى هذا المجلد للـ repository (زر Add file ← Upload files، اسحب كل الملفات والمجلدات).
3. ادخل share.streamlit.io وسجّل بحساب GitHub، ثم Create app ← Deploy a public app from GitHub.
4. اختر الـ repository، الفرع `main`، و Main file path: `dashboard/app.py`
5. من Advanced settings اختر Python 3.12 أو 3.13، وفي خانة Secrets الصق (للشات بوت فقط):
   ANTHROPIC_API_KEY = "مفتاحك هنا"
6. اضغط Deploy. بعد دقيقتين يطلع لك رابط مثل https://اسم-التطبيق.streamlit.app

ملاحظات:
- لا ترفع مفتاح الـ API داخل الملفات أبداً، ضعه في Secrets فقط.
- بدون المفتاح تشتغل كل الصفحات ما عدا ردود الشات بوت.
- التطبيق ينام لو ما أحد فتحه أيام، يصحى بضغطة زر.
