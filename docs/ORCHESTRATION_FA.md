# AADF v0.3 — اجرای خودگردان محدود در OpenCode
## روش روزانه پیشنهادی
پروژه مقصد را باز کن. در Build (جلسه اصلی، نه child) دستور `/aadf-auto درخواست اصلی` را بزن. ابتدا برنامه، معیار پذیرش، تسک‌ها، فرمان‌های تست و بودجه را بررسی و تأیید کن. Agent اصلی پس از تأیید باید ابزارها را واقعاً فراخوانی کند و بدون انتقال پرامپت بین ChatGPT و OpenCode مراحل عادی را ادامه دهد. عملیات حساس همچنان به تأیید جداگانه نیاز دارند.

`/aadf-orchestrate-status` وضعیت را فقط می‌خواند. `/aadf-orchestrate-resume` ادامه از مرحله قبلی را هدایت می‌کند؛ `/aadf-orchestrate-audit` بررسی شواهد است. دستورهای قدیمی نیز برقرارند.

## قرارداد CLI برای Agent و توسعه‌دهنده
تمام مثال‌ها برای پوشه پروژه نصب‌شده‌اند. در مادر از tools/orchestrator.py استفاده شود. ابتدا تسک‌های واقعی موجود را با aadf.py report بررسی کن. پس از تأیید کاربر، در صورت نیاز تسک جدید ثبت کن و شناسه واقعی را به‌کار ببر. فایل .aadf/run-plans/plan.json را به عنوان نمونه زیر با ID واقعی بساز:
```json
{
  "scope": "Implement approved task management fix only",
  "acceptance": ["All existing and new regression tests pass", "Independent review approves changes"],
  "task_ids": [7],
  "verification": [["python", "-B", "-m", "unittest", "discover", "-s", "tests", "-v"]]
}
```
argv فهرست آرگومان است نه رشته shell. کد تست می‌تواند عملیات واقعی انجام دهد؛ بررسی و مجوز کاربر الزامی است. ابزار تست executable را resolve می‌کند و plan/hash نهایی را نمایش می‌دهد. اگر مسیر اجرایی یا scope با تأیید کاربر فرق داشت، دوباره سؤال کن.
```cmd
python .aadf/tools/orchestrator.py list
python .aadf/tools/orchestrator.py start "Fix regression" --plan .aadf/run-plans/plan.json --max-retries 3 --max-steps 30 --max-minutes 90
python .aadf/tools/orchestrator.py approve 1 --hash HASH_FROM_START
python .aadf/tools/orchestrator.py next 1
python .aadf/tools/orchestrator.py implemented 1 --note "Actual changed files and tool evidence"
python .aadf/tools/orchestrator.py verify 1
python .aadf/tools/orchestrator.py history 1
```
شماره run و HASH واقعی را جایگزین کن. approve باید فقط بعد از تأیید کاربر و تطابق دقیق طرح اجرا شود. فرمان verify همان argv تأییدشده را بدون shell با cwd پروژه اجرا می‌کند و نتیجه واقعی exit code، زمان و حداکثر ۱۲ کیلوبایت انتهای خروجی هر فرمان را در دیتابیس نگه می‌دارد. موفقیت exit code به‌تنهایی همه معیارهای پذیرش را ثابت نمی‌کند.

در مرحله review، عامل اصلی باید چهار گزارش مستقل واقعی از tester/reviewer/security/documentation بگیرد. نمونه JSON (مقادیر نمونه را جایگزین کن؛ هرگز از شناسه فرضی استفاده نکن):
```json
[
  {"role":"tester","verdict":"pass","invocation":"ACTUAL_TOOL_CALL_1","evidence":"Actual test findings"},
  {"role":"reviewer","verdict":"pass","invocation":"ACTUAL_TOOL_CALL_2","evidence":"Actual code findings"},
  {"role":"security","verdict":"pass","invocation":"ACTUAL_TOOL_CALL_3","evidence":"Actual security findings"},
  {"role":"documentation","verdict":"pass","invocation":"ACTUAL_TOOL_CALL_4","evidence":"Actual documentation findings"}
]
```
اگر عامل در دسترس نبود verdict=unavailable ثبت کن و شواهد واقعی خطا را بنویس. فیلد invocation برای unavailable لازم نیست. کنترل‌کننده تکراری نبودن شناسه‌های گزارش را بررسی می‌کند اما نمی‌تواند صحت آن‌ها را از OpenCode مستقلاً تأیید کند.
```cmd
python .aadf/tools/orchestrator.py review 1 --file .aadf/run-plans/reviews.json
python .aadf/tools/orchestrator.py next 1
```
اگر تست یا بازبینی fail باشد، تا سقف retries مرحله implementation دوباره باز می‌شود. از history دلیل واقعی را بخوان و دستور اصلاحی محدود بساز. unavailable، خطای اجرای تست یا timeout باعث blocked می‌شود. بعد از هر تغییر کد که شواهد قبلی را نامعتبر می‌کند، rework را اجرا و دوباره تست و بازبینی بگیر. پس از بررسی همه پذیرش‌ها، تسک‌های مرتبط را با یادداشت شواهد تکمیل و سپس run را complete کن.
```cmd
python .aadf/tools/orchestrator.py complete 1 --note "Acceptance criteria verified with actual evidence"
python .aadf/tools/orchestrator.py status 1
```
## محدودیت و بازیابی
- bounded (پیش‌فرض): یک تأیید برنامه؛ اصلاحات عادی در محدوده مجاز. manual: قبل از هر مرحله active دستور allow ID --note پس از تأیید کاربر لازم است. حالت بدون نظارت کامل ارائه نمی‌شود.
- حداکثر retries تعداد چرخه اصلاح مجاز است، نه تعداد فراخوانی مدل. سقف steps تعداد انتقال مراحل کنترل‌شده؛ سقف زمان از start تا پایان (حتی زمان انتظار تأیید) است. هر فرمان تست حداکثر ۳۰۰ ثانیه و کمتر از باقی‌مانده زمان اجرا می‌شود. این‌ها محدودیت سخت توکن یا هزینه API نیستند. مدل ممکن است خارج از ابزار فراخوانی‌های دیگری انجام دهد؛ از داشبورد provider برای هزینه استفاده کن.
- blocked برای مانع واقعی با block ID --note؛ پس از رفع مانع و اجازه کاربر resume ID --note. در صورت اتمام بودجه، resume مجاز نیست؛ صرفاً با تصمیم جدید کاربر و لغو run قبلی، برنامه تازه بساز.
- اگر فرایند تست قطع شد، phase=verifying باقی می‌ماند. قبل از recover ID --note باید با مشاهده واقعی مطمئن شوی فرایند و فرزندان آن متوقف شده‌اند؛ recover فقط state را تغییر می‌دهد، هیچ فرایندی را متوقف نمی‌کند. سپس resume. در صورت timeout فرزندان ممکن است باقی بمانند، بررسی لازم است.
- rework ID --note برای بازگشت از verification/review/finalize به implementation با مصرف retry. cancel ID --note فقط پس از اجازه؛ هیچ فایل یا تسکی حذف نمی‌شود.
- list/status/next/history در نبود فایل دیتابیس ایجاد نمی‌کنند. SQLite مستقل .aadf/orchestrator.sqlite3 است. Task tracker قبلی دست‌نخورده باقی می‌ماند؛ صرفاً Agent با ابزار tracker وضعیت تسک را به‌روز می‌کند.
- ابزار خودش LLM فراخوانی نمی‌کند. OpenCode primary session راهبر اجرای مراحل و Agentهاست. اجرای پس‌زمینه بدون OpenCode، تضمین ادامه بعد از قطع runtime، ثبت خودکار API token/cost و اثبات اصالت تأیید انسانی ارائه نشده‌اند.
- ابزار shell اجرا نمی‌کند و فرمان‌های تست باید از برنامه تأییدشده باشند؛ اما subprocess و Agent sandbox نیستند و خود تست ممکن است به فایل یا شبکه دسترسی داشته باشد. bash/cmd و wrapperهای .bat/.cmd عمداً مستقیماً پذیرفته نمی‌شوند؛ از executable واقعی یا ماژول Python استفاده کن. اجرای تست غیرپایتونی با executable واقعی ممکن است. داده‌های محرمانه یا خروجی‌ها را بدون بررسی ارسال نکن.
