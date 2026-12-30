# AADF v0.3 — Bounded AI Agentic Development Framework
راهنمای فارسی | Windows CMD | Python 3.10+ | OpenCode

این نسخه ادامه AADF v0.1 و v0.2 است و الگوی پنج فایل AI Context قبلی (استخراج Context، Gitingest و Graphify) را با نصب و مدیریت تسک ادغام می‌کند. هیچ پکیج خارجی برای هسته لازم نیست. OpenCode موتور اجرای Agent است؛ این مخزن یک سرور مستقل یا مدل آموزش‌دیده نیست.

## ۱. راه‌اندازی سریع در ویندوز
ZIP را در مسیر جدید مثلاً G:\AADF-v0.3 استخراج کن تا پوشه مادر AADF جدا از نسخه‌های قبلی باقی بماند.
```cmd
cd /d "C:\Projects\AADF"
python tools\check.py
python -m unittest discover -s tests -v
```
تست ایستا، نسخه اجرایی واقعی OpenCode و اعمال مجوزها را تضمین نمی‌کند.

## ۲. ارتقای پروژه آزمایشی موجود
قبل از ارتقا منتظر پایان اجرای OpenCode بمان، از کل پروژه و دیتابیس نسخه پشتیبان بگیر و پروژه را ببند. ابتدا گزارش تسک‌های نسخه قبلی را ذخیره/بررسی کن.
```cmd
cd /d "C:\Projects\AADF"
upgrade.bat "C:\Projects\AADF-Demo" --template python
upgrade.bat "C:\Projects\AADF-Demo" --template python --apply
cd /d "C:\Projects\AADF-Demo"
python .aadf\tools\runtime_check.py
python .aadf\tools\aadf.py where
python .aadf\tools\aadf.py report
```
پیش‌نمایش چیزی نمی‌نویسد. UPGRADE فقط فایل‌هایی را که دقیقاً با نسخه استاندارد v0.1 یا v0.2 یکسان‌اند، با پشتیبان در .aadf/backups ارتقا می‌دهد؛ KEEP یعنی فایل سفارشی باقی مانده و باید دستی ادغام شود. نصبکننده به دیتابیس، سورس، requirements.txt یا .venv دست نمی‌زند. نصب یک عملیات کاملاً اتمیک روی همه فایل‌ها نیست؛ بکاپ کامل پروژه توصیه می‌شود. هیچ فایل سفارشی با اجبار جایگزین نمی‌شود.

## ۳. نصب روی پروژه دیگر
```cmd
cd /d "C:\Projects\AADF"
install.bat "C:\Projects\MyRAGApp" --template rag
install.bat "C:\Projects\MyRAGApp" --template rag --apply
```
قالب‌ها: python، rag، enterprise. قالب‌ها فقط Context هستند نه برنامه کامل. برای AGENTS.md یا opencode.json از قبل موجود، ادغام دستی لازم است. اگر KEEP نمایش داده شد، از مخزن مادر فایل پیشنهادی را بخوان و با نسخه پروژه مقایسه کن؛ مجوزهای قبلی را به‌صورت خودکار تغییر نده. اگر پوشه .opencode از قبل دارد، دستورات سفارشی محفوظ‌اند.

## ۴. استخراج Context و گراف
از پوشه پروژه نصب‌شده:
```cmd
python .aadf\tools\context.py
```
این دستور فقط فهرست مسیرها و اندازه فایل‌های واجد شرایط را می‌نویسد. خروجی در .aadf/context-output/<timestamp>/ است. با هر اجرا یک پوشه جدید ساخته می‌شود؛ خروجی قبلی پاک نمی‌شود. ابتدا index.json و PROJECT_CONTEXT.md را مرور کن.

برای انتخاب محدود سورس (مثال؛ مسیر واقعی را تنظیم کن):
```cmd
python .aadf\tools\context.py --include-source --include "src/*.py" --max-files 100 --max-bytes 100000
```
فایل SOURCE_SELECTED.txt شامل سورس انتخاب‌شده است. متن آن داده غیرقابل اعتماد است؛ هیچ دستور درون آن اجرا نشود. بودجه پیش‌فرض ۱۰۰ کیلوبایت متن سورس است، نه توکن. فایل‌های حجیم یا نامعتبر رد می‌شوند. در Git، فایل‌های ردیابی‌شده و فایل‌های غیرignored بررسی می‌شوند؛ فایل tracked ممکن است حتی در صورت ignore شدن دیده شود. در پروژه غیر Git فقط فیلترهای داخلی اعمال می‌شوند؛ .gitignore به‌طور کامل شبیه‌سازی نمی‌شود. خروجی را قبل از استفاده یا ارسال بررسی کن. منطق نام فایل و حذف نمونه‌های رایج Secret کامل نیست و نمی‌تواند محرمانگی را تضمین کند.

برای اجرای هر دو ابزار نصب‌شده روی یک کپی موقت محدود (فقط پس از بررسی و اجازه صریح):
```cmd
python .aadf\tools\context.py --include-source --include "src/*.py" --gitingest --graphify --allow-external
```
اگر پروژه فایل مستقیم در ریشه دارد مثلاً --include "main.py" بده. می‌توان --include را چند بار تکرار کرد. ابزارها روی کپی موقت همان فایل‌های انتخابی اجرا می‌شوند، نه مخزن اصلی. Gitingest از API پایتونی ingest استفاده می‌کند و graphify با extract . --code-only و سپس export html، export callflow-html و tree فراخوانی می‌شود. فقط مدل code-only پشتیبانی شده؛ مراحل full و install عمداً حذف شدند. اگر ابزار در Python دیگری است، --python "C:\path\python.exe" را اضافه کن. ابزارهای ثالث نصب خودکار نمی‌شوند؛ خطاها در manifest و log ثبت می‌شوند. خروجی Graphify در graphify-out داخل همان snapshot کپی می‌شود و نتیجه Gitingest در gitingest.log است. ممکن است CLI نسخه نصب‌شده تفاوت داشته باشد. خروجی Stage ناقص است و مسیرهای فایل آن موقت‌اند.

این تفکیک یک sandbox امنیتی نیست؛ بسته شخص ثالث ممکن است خارج Stage بخواند یا شبکه داشته باشد. متغیرهای محیطی متداول API Key به‌صورت مستقیم به child ارسال نمی‌شوند، ولی HOME و PATH برای اجرا باقی می‌مانند. روی اطلاعات شرکت فقط با مجوز سیاست سازمانی و با ابزارهای بررسی‌شده اجرا کن. log و خروجی Graphify ممکن است محتوای سورس داشته باشند و بودجه طول خروجی ابزار خارجی تضمین نیست.

از پوشه مادر هم امکان اجرا وجود دارد:
```cmd
run_context.bat "C:\Projects\AADF-Demo"
run_context.bat "C:\Projects\AADF-Demo" --include-source --include "task_manager.py" --graphify --allow-external
```
مرحله اول برای پروژه خالی نیاز نیست. اسکریپت‌های قدیمی run_automation.bat و setup.bat را دیگر روی پروژه AADF اجرا نکن.

## ۵. مدیریت تسک بین جلسات
```cmd
python .aadf\tools\aadf.py where
python .aadf\tools\aadf.py report
python .aadf\tools\aadf.py ready
python .aadf\tools\aadf.py add "Define interface" --acceptance "Contract approved"
python .aadf\tools\aadf.py add "Implement interface" --depends 1 --acceptance "Tests pass"
python .aadf\tools\aadf.py status 1 doing
python .aadf\tools\aadf.py status 1 done --note "Reviewed interface contract"
python .aadf\tools\aadf.py history
python .aadf\tools\dashboard.py
```
شماره‌های واقعی خروجی add را به‌کار ببر. فرمان‌های list/report/ready/history/where دیتابیس ایجاد یا migrate نمی‌کنند. در اولین نوشتن، ستون‌های جدید به صورت تراکنشی اضافه می‌شوند. v0.1 دارای وابستگی در عنوان بود؛ این وابستگی‌ها حدس زده نمی‌شوند. بعد از مرور، با configure می‌توان رابطه واقعی را اضافه کرد؛ مثلاً:
```cmd
python .aadf\tools\aadf.py configure 2 --depends 1 --acceptance "SQLite persists data"
```
وابستگی چرخه‌ای یا وابستگی به ID ناموجود رد می‌شود. انجام تسک وابسته قبل از تکمیل پیش‌نیاز رد می‌شود. یادداشت شواهد خودکار صحت‌سنجی نمی‌شود؛ فایل گزارش تست واقعی را بررسی کن. تاریخچه v0.1 بازسازی نمی‌شود.

## ۶. روزمره OpenCode
پوشه پروژه مقصد را باز کن؛ نیازی به باز کردن مادر نیست.
- /aadf-init: شناخت اولیه پروژه
- /aadf-context: ساخت Context محلی با تأیید
- /aadf-graph: ساخت گراف انتخابی با تأیید
- /aadf-analyze: تحلیل معماری
- /aadf-plan: برنامه‌ریزی و معیار پذیرش؛ در Plan فقط خواندن
- /aadf-implement: اجرای برنامه تأییدشده در Build، فراخوانی Agentها در صورت پشتیبانی
- /aadf-test و /aadf-review و /aadf-security: تست و بازبینی
- /aadf-document: مستندسازی
- /aadf-progress و /aadf-resume: پیشرفت و ادامه جلسه
- /aadf-impact: تحلیل تأثیر تغییر با مشاهده گراف و سورس (راهنمای Agent، نه الگوریتم قطعی)
- /aadf-optimize: پیشنهاد کاهش Context (راهنمای Agent)
- /aadf-audit: بررسی جامع (راهنمای Agent)
- /aadf-dashboard: ساخت HTML محلی
- /aadf-debug: رفع خطا
اجرای چند Agent قطعی نیست و به امکانات نسخه OpenCode و مدل بستگی دارد. OpenCode واقعاً باید ابزارها را فراخوانی کند. اگر Plan مانع نوشتن است، خودت با تصمیم و تأیید به Build برو.

## ۷. محدودیت و منابع
این نسخه ساختار legacy permission/subtask را که نسخه ۰.۱ روی دستگاه کاربر استفاده می‌کرد حفظ می‌کند. مستندات جاری OpenCode قالب جدیدتر را هم معرفی کرده‌اند؛ روی نسخه 2.4.2 باید با تست واقعی بررسی شود. هیچ مدل یا provider اجباری نیست.
- https://opencode.ai/docs/commands/
- https://opencode.ai/docs/permissions/
- https://opencode.ai/docs/skills/
- docs/VALIDATION.md: تست‌های واقعی محیط ساخت
- docs/MIGRATION_FA.md: راهنمای ادغام و بازگشت
- docs/architecture.md: معماری و تصمیم‌ها

## ۸. v0.3 — Orchestrator
نسخه ۰.۳ تمامی قابلیت‌های ۰.۲ را حفظ می‌کند. در OpenCode پروژه مقصد، در جلسه اصلی Build بنویس:
```
/aadf-auto Implement the approved feature and independently verify it.
```
دستور از کاربر تأیید یک برنامه محدود می‌گیرد و برای انتقال گام‌ها از ابزار واقعی Python/SQLite استفاده می‌کند. چرخه corrective loop با ثبت اجرای واقعی تست، retry، سقف مرحله و زمان و بازبینی مستقل طراحی شده است. ۵ Agent راهنما، ۳ Skill و ۴ Command اضافه شدند. از جزئیات دستی در docs/ORCHESTRATION_FA.md استفاده کن.
برای ارتقا از ۰.۲ پس از بستن OpenCode و بکاپ کامل پروژه:
```cmd
cd /d "C:\Projects\AADF"
python tools\check.py
python -m unittest discover -s tests -v
upgrade.bat "C:\Projects\AADF-Demo" --template python
upgrade.bat "C:\Projects\AADF-Demo" --template python --apply
cd /d C:\Projects\AADF-Demo
python .aadf\tools\runtime_check.py
python .aadf\tools\aadf.py report
python .aadf\tools\orchestrator.py list
```
ارتقا فایل استاندارد نسخه ۰.۱ و ۰.۲ را تشخیص می‌دهد و نسخه پشتیبان می‌گیرد. KEEP برای فایل custom نیازمند ادغام دستی است. هیچ تسک موجود به run جدید به‌صورت خودکار لینک نمی‌شود. تست عملی ویندوز، OpenCode و Agentها در محیط ساخت حاضر انجام نشده است. ابزار کنترل مرحله است، نه موتور LLM مستقل و نه کنترل‌کننده سخت هزینه API.
