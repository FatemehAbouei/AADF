# Architecture / معماری
```mermaid
flowchart TD
 U[User] --> O[OpenCode]
 O --> C[Namespaced commands]
 C --> A[Specialist agents]
 A --> S[On-demand skills]
 A --> T[Local tools]
 T --> D[(Project SQLite)]
 T --> X[Bounded metadata/source selection]
 X --> Z[Timestamped local context output]
 X --> G[Explicitly approved temporary stage]
 G --> I[Gitingest adapter]
 G --> F[Graphify code-only adapter]
 I --> Z
 F --> Z
 D --> H[Offline HTML dashboard]
 A --> R[Independent review]
 R --> U
```
از AI Job Search تفکیک Command/Skill/Agent و بازبینی مستقل و ابزارهای قطعی را حفظ کردیم. از AI Context قبلی ایده manifest، فهرست فایل‌ها، Gitingest و خروجی graph را گرفتیم؛ پیاده‌سازی انتخاب محدود جدید است. پاکسازی خودکار، graphify install و بازنویسی requirements حذف شده‌اند. Stage فقط محدودکننده دامنه داده است، نه sandbox؛ گراف partial است. مدل تصمیم می‌گیرد چه ابزارهایی اجرا شوند و وضعیت واقعی اجرا باید بررسی شود.

## v0.3 controlled corrective loop
```mermaid
flowchart TD
 U[User-approved plan] --> P[Primary OpenCode Build session]
 P --> S[SQLite state controller]
 S --> I[Developer implementation]
 I --> V[Actual approved test subprocess]
 V -->|fails within budget| F[Focused corrective prompt]
 F --> I
 V -->|passes| R[Independent review agent reports]
 R -->|findings| F
 R -->|unavailable or budget exhausted| B[Blocked / human gate]
 R -->|all pass| E[Verify linked tasks and complete]
 S --> D[Run history and dashboard]
```
Primary session drives model calls. State machine validates transitions and gates completion on recorded test exit codes, review attestations and linked tasks. It does not independently validate LLM invocations, enforce permissions outside its boundary, or measure provider-billed tokens.
