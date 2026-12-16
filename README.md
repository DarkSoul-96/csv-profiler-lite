# csv-profiler-lite

[![CI](https://github.com/DarkSoul-96/csv-profiler-lite/actions/workflows/ci.yml/badge.svg)](https://github.com/DarkSoul-96/csv-profiler-lite/actions/workflows/ci.yml)

A dependency-free Python CLI that profiles a CSV file in seconds: row and
column counts, missing values, inferred column types (integer, float,
boolean, date, text), uniqueness, top values, duplicate rows, and basic
numeric statistics (min, max, mean, median).

أداة سطر أوامر بلغة بايثون، بدون أي مكتبات خارجية، تحلّل أي ملف CSV في
ثوانٍ: عدد الصفوف والأعمدة، القيم الناقصة، نوع كل عمود (عدد صحيح، عدد
عشري، قيمة منطقية، تاريخ، نص)، القيم الفريدة، أكثر القيم تكرارًا،
الصفوف المكررة، وإحصائيات رقمية أساسية (الأصغر، الأكبر، المتوسط، الوسيط).

> **Disclosure / إفصاح:** This project was built with AI assistance under
> Mohamed's supervision and review; it was not hand-written by him.
> هذا المشروع بُني بمساعدة الذكاء الاصطناعي تحت إشراف محمد ومراجعته،
> ولم يكتبه بيده.

## Requirements / المتطلبات

- Python 3.10 or newer. No third-party packages.
- بايثون 3.10 أو أحدث، وبدون أي مكتبات خارجية.

## Usage / الاستخدام

```bash
python csv_profiler_lite.py examples/people.csv
```

```text
File: examples/people.csv
Rows: 4  Columns: 4  Duplicate rows: 1

- name [text] count=4 missing=0 unique=3
    top: Ali×2, Mona×1, Sara×1
- city [text] count=3 missing=1 unique=2
    top: Dubai×2, Cairo×1
- score [integer] count=4 missing=0 unique=3 min=7.0 max=10.0 mean=9.0 median=9.5
    top: 10×2, 7×1, 9×1
- joined [date] count=4 missing=0 unique=3
    top: 2026-01-05×2, 2026-02-11×1, 2026-03-01×1
```

Machine-readable output, a custom delimiter, or fewer top values:

```bash
python csv_profiler_lite.py data.csv --json
python csv_profiler_lite.py data.csv --delimiter ';' --top 3
```

The delimiter (`,`, `;`, tab, or `|`) is auto-detected when not given.
UTF-8 files with or without a BOM are accepted. The tool only reads the
file; it never modifies it.

يُكتشف الفاصل (`,` أو `;` أو تاب أو `|`) تلقائيًا إن لم تحدّده، وتُقبل
ملفات UTF-8 مع BOM أو بدونه. الأداة تقرأ الملف فقط ولا تعدّله أبدًا.

## Library use / الاستخدام كمكتبة

```python
from csv_profiler_lite import profile_file

profile = profile_file("data.csv")
print(profile["rows"], profile["duplicate_rows"])
```

## Tests / الاختبارات

```bash
python -m unittest discover -s tests -v
```

## License / الترخيص

MIT — see [LICENSE](LICENSE).
