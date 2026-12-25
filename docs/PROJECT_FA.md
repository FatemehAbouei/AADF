# AADF v0.2 در پروژه نصب‌شده
در OpenCode پوشه همین پروژه را باز کن. در Plan تحلیل کن و در Build با تأیید کاربر کار را ثبت و اجرا کن.
```cmd
python .aadf/tools/runtime_check.py
python .aadf/tools/aadf.py report
python .aadf/tools/aadf.py ready
python .aadf/tools/context.py
python .aadf/tools/dashboard.py
```
خروجی Context محلی است. پیش‌فرض فقط نام و اندازه فایل‌ها را می‌نویسد. برای استخراج سورس، ابتدا دامنه و محرمانگی را بررسی کن. برای Graphify و Gitingest از دستورهای README مخزن مادر استفاده کن.

## v0.3
دستور `/aadf-auto` را در جلسه اصلی Build اجرا کن. راهنمای `.aadf/ORCHESTRATION.md` را بخوان. عملیات حساس، طرح اولیه و فرمان‌های تست به تأیید کاربر نیاز دارند. برای گزارش وضعیت `python .aadf/tools/orchestrator.py list` یا `/aadf-orchestrate-status` را اجرا کن.
