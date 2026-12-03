"""Murojaatlarni Excel (.xlsx) faylga eksport qilish: statistika, diagrammalar, jadvallar."""
import io
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

from app.config import fmt, now
from app.texts import CATEGORIES, STATUSES, t

# ---------------------------------------------------------------- filtr yorliqlari
TYPE_LABELS = {"all": "Hammasi", "complaint": "📝 Shikoyatlar", "suggestion": "💡 Takliflar"}
ANON_LABELS = {"all": "Hammasi", "anon": "🕶 Faqat anonim", "named": "👤 Faqat ism bilan"}
PERIOD_LABELS = {
    "all": "Butun davr", "today": "Bugun", "yesterday": "Kecha", "7d": "Oxirgi 7 kun",
    "30d": "Oxirgi 30 kun", "month": "Shu oy", "prev_month": "O'tgan oy", "year": "Shu yil",
}
DEFAULT_FILTER = {"type": "all", "status": "all", "cat": "all", "period": "all", "anon": "all",
                  "custom_from": None, "custom_to": None}


def plain(label: str) -> str:
    """Emoji'ni olib tashlaydi: '✅ Yakunlandi' -> 'Yakunlandi'."""
    return label.split(" ", 1)[1] if " " in label else label


def status_label(st: str) -> str:
    return "Hammasi" if st == "all" else t("uz", f"st_{st}")


def cat_label(cat: str) -> str:
    return "Hammasi" if cat == "all" else t("uz", f"cat_{cat}")


def period_label(f: dict) -> str:
    if f["period"] == "custom":
        return f"{f['custom_from']} — {f['custom_to']}"
    return PERIOD_LABELS[f["period"]]


def resolve_period(f: dict) -> dict:
    """Davrni aniq sana chegaralariga aylantiradi (date_from <= created_at < date_to)."""
    n = now()
    day = n.replace(hour=0, minute=0, second=0, microsecond=0)
    p, frm, to = f["period"], None, None
    if p == "today":
        frm = day
    elif p == "yesterday":
        frm, to = day - timedelta(days=1), day
    elif p == "7d":
        frm = n - timedelta(days=7)
    elif p == "30d":
        frm = n - timedelta(days=30)
    elif p == "month":
        frm = day.replace(day=1)
    elif p == "prev_month":
        to = day.replace(day=1)
        frm = (to - timedelta(days=1)).replace(day=1)
    elif p == "year":
        frm = day.replace(month=1, day=1)
    elif p == "custom":
        frm = datetime.strptime(f["custom_from"], "%d.%m.%Y").replace(tzinfo=n.tzinfo)
        to = datetime.strptime(f["custom_to"], "%d.%m.%Y").replace(tzinfo=n.tzinfo) + timedelta(days=1)
    return {**f, "date_from": fmt(frm) if frm else None, "date_to": fmt(to) if to else None}


def describe(f: dict) -> str:
    return (f"Turi: {plain(TYPE_LABELS[f['type']]) if f['type'] != 'all' else 'Hammasi'}; "
            f"Holat: {plain(status_label(f['status'])) if f['status'] != 'all' else 'Hammasi'}; "
            f"Kategoriya: {plain(cat_label(f['cat'])) if f['cat'] != 'all' else 'Hammasi'}; "
            f"Davr: {period_label(f)}; "
            f"Yuboruvchi: {plain(ANON_LABELS[f['anon']]) if f['anon'] != 'all' else 'Hammasi'}")


# ---------------------------------------------------------------- stil
NAVY = "1F4E78"
STATUS_FILL = {"new": "DDEBF7", "reviewing": "FFF2CC", "in_progress": "FCE4D6",
               "resolved": "C6EFCE", "rejected": "FFC7CE"}
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEAD_FONT = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor=NAVY)
DATE_FMT = "dd.mm.yyyy hh:mm"


def _dt(value: str | None) -> datetime | None:
    return datetime.strptime(value, "%Y-%m-%d %H:%M:%S") if value else None


def _hours(a: dict) -> float | None:
    if not a["closed_at"]:
        return None
    return round((_dt(a["closed_at"]) - _dt(a["created_at"])).total_seconds() / 3600, 1)


def _add_table(ws, name: str, ncols: int, nrows: int, style: str = "TableStyleMedium2") -> None:
    ref = f"A1:{get_column_letter(ncols)}{nrows + 1}"
    tbl = Table(displayName=name, ref=ref)
    tbl.tableStyleInfo = TableStyleInfo(name=style, showRowStripes=True)
    ws.add_table(tbl)


def _section_header(ws, row: int, col: int, title: str, width: int) -> None:
    ws.merge_cells(start_row=row, start_column=col, end_row=row, end_column=col + width - 1)
    c = ws.cell(row=row, column=col, value=title)
    c.font = Font(bold=True, size=12, color=NAVY)


def _small_table(ws, row: int, col: int, headers: list[str], rows: list[list]) -> int:
    """Kichik jadval chizadi, oxirgi qator raqamini qaytaradi."""
    for j, h in enumerate(headers):
        c = ws.cell(row=row, column=col + j, value=h)
        c.font, c.fill, c.border = HEAD_FONT, HEAD_FILL, BORDER
        c.alignment = Alignment(horizontal="center")
    for i, r in enumerate(rows, 1):
        for j, v in enumerate(r):
            c = ws.cell(row=row + i, column=col + j, value=v)
            c.border = BORDER
            if j:
                c.alignment = Alignment(horizontal="center")
    return row + len(rows)


# ---------------------------------------------------------------- varaqlar
APPEAL_HEADERS = ["ID", "Sana", "Turi", "Kategoriya", "Holati", "Anonim", "F.I.Sh", "Telefon",
                  "Fakultet/guruh", "Telegram", "Til", "Murojaat matni", "Fayl", "Javoblar soni",
                  "Oxirgi javob", "Baho (1-5)", "Yangilangan", "Yopilgan", "Hal qilish vaqti (soat)"]
APPEAL_WIDTHS = [6, 16, 11, 22, 18, 8, 24, 15, 26, 20, 5, 60, 6, 9, 45, 9, 16, 16, 12]


def _appeals_sheet(wb: Workbook, title: str, table_name: str, appeals: list[dict]) -> None:
    ws = wb.create_sheet(title)
    ws.append(APPEAL_HEADERS)
    for a in appeals:
        anon = bool(a["is_anonymous"])
        ws.append([
            a["id"], _dt(a["created_at"]),
            plain(t("uz", "type_" + a["type"])), plain(t("uz", "cat_" + a["category"])),
            plain(t("uz", "st_" + a["status"])), "Ha" if anon else "Yo'q",
            None if anon else a["full_name"], None if anon else a["phone"], None if anon else a["faculty"],
            None if anon else (f"@{a['tg_username']}" if a["tg_username"] else a["tg_name"]),
            a["lang"], a["text"], "Ha" if a["file_id"] else "", a["replies_count"], a["last_reply"],
            a["rating"], _dt(a["updated_at"]), _dt(a["closed_at"]), _hours(a),
        ])
    for i, w in enumerate(APPEAL_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row, a in zip(ws.iter_rows(min_row=2), appeals):
        for c in row:
            c.alignment = Alignment(vertical="top", wrap_text=c.column in (12, 15))
        for idx in (1, 16, 17):  # Sana, Yangilangan, Yopilgan
            row[idx].number_format = DATE_FMT
        row[4].fill = PatternFill("solid", fgColor=STATUS_FILL[a["status"]])
    ws.freeze_panes = "C2"
    _add_table(ws, table_name, len(APPEAL_HEADERS), len(appeals))


def _history_sheet(wb: Workbook, logs: list[dict]) -> None:
    ws = wb.create_sheet("Javoblar tarixi")
    ws.append(["Murojaat ID", "Sana", "Admin", "Amal", "Qiymat"])
    for log in logs:
        is_status = log["action"] == "status"
        ws.append([
            log["appeal_id"], _dt(log["created_at"]), log["admin_name"] or str(log["admin_id"]),
            "Holat o'zgardi" if is_status else "Javob yozildi",
            plain(t("uz", "st_" + log["value"])) if is_status else log["value"],
        ])
    for i, w in enumerate([12, 16, 24, 16, 80], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        row[1].number_format = DATE_FMT
        row[4].alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    _add_table(ws, "JavoblarTarixi", 5, len(logs), "TableStyleMedium4")


def _summary_sheet(ws, appeals: list[dict], f: dict) -> None:
    ws.title = "Umumiy statistika"
    ws.sheet_view.showGridLines = False
    ws.merge_cells("A1:H1")
    ws["A1"] = "Murojaatlar hisoboti"
    ws["A1"].font = Font(bold=True, size=18, color=NAVY)
    ws["A2"] = f"Yaratilgan: {now().strftime('%d.%m.%Y %H:%M')}"
    ws["A3"] = f"Filtrlar: {describe(f)}"
    ws["A2"].font = ws["A3"].font = Font(italic=True, color="595959")

    total = len(appeals)
    by_type = Counter(a["type"] for a in appeals)
    by_status = Counter(a["status"] for a in appeals)
    rated = [a["rating"] for a in appeals if a["rating"]]
    hours = [h for a in appeals if a["status"] == "resolved" and (h := _hours(a)) is not None]
    kpis = [
        ("Jami", total),
        ("Shikoyatlar", by_type.get("complaint", 0)),
        ("Takliflar", by_type.get("suggestion", 0)),
        ("Anonim", sum(1 for a in appeals if a["is_anonymous"])),
        ("Hal qilingan", f"{round(100 * by_status.get('resolved', 0) / total) if total else 0}%"),
        ("O'rtacha baho", round(sum(rated) / len(rated), 2) if rated else "—"),
        ("O'rt. hal qilish (soat)", round(sum(hours) / len(hours), 1) if hours else "—"),
    ]
    for j, (label, value) in enumerate(kpis, 1):
        h = ws.cell(row=5, column=j, value=label)
        v = ws.cell(row=6, column=j, value=value)
        h.font, h.fill = HEAD_FONT, HEAD_FILL
        v.font = Font(bold=True, size=16, color=NAVY)
        for c in (h, v):
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = BORDER
    ws.row_dimensions[5].height = 30
    ws.row_dimensions[6].height = 32

    # --- holatlar + pie
    r = 9
    _section_header(ws, r, 1, "Holat bo'yicha", 3)
    end = _small_table(ws, r + 1, 1, ["Holat", "Soni", "Ulush"], [
        [plain(t("uz", "st_" + s)), by_status.get(s, 0),
         f"{round(100 * by_status.get(s, 0) / total) if total else 0}%"] for s in STATUSES])
    for i, s in enumerate(STATUSES, 1):
        ws.cell(row=r + 1 + i, column=1).fill = PatternFill("solid", fgColor=STATUS_FILL[s])
    pie = PieChart()
    pie.title = "Holatlar"
    pie.add_data(Reference(ws, min_col=2, min_row=r + 1, max_row=end), titles_from_data=True)
    pie.set_categories(Reference(ws, min_col=1, min_row=r + 2, max_row=end))
    pie.dataLabels = DataLabelList()
    pie.dataLabels.showPercent = True
    pie.height, pie.width = 7.5, 12
    ws.add_chart(pie, f"E{r}")

    # --- kategoriyalar + bar
    r = 27
    _section_header(ws, r, 1, "Kategoriya bo'yicha", 5)
    cat_rows = []
    for c in CATEGORIES:
        items = [a for a in appeals if a["category"] == c]
        cat_rows.append([plain(t("uz", "cat_" + c)), len(items),
                         sum(a["type"] == "complaint" for a in items),
                         sum(a["type"] == "suggestion" for a in items),
                         sum(a["status"] == "resolved" for a in items)])
    cat_rows.sort(key=lambda x: -x[1])
    end = _small_table(ws, r + 1, 1, ["Kategoriya", "Jami", "Shikoyat", "Taklif", "Yakunlangan"], cat_rows)
    bar = BarChart()
    bar.type, bar.grouping, bar.overlap = "bar", "stacked", 100
    bar.title = "Kategoriyalar (shikoyat / taklif)"
    bar.add_data(Reference(ws, min_col=3, max_col=4, min_row=r + 1, max_row=end), titles_from_data=True)
    bar.set_categories(Reference(ws, min_col=1, min_row=r + 2, max_row=end))
    bar.height, bar.width = 8, 14
    ws.add_chart(bar, f"G{r}")

    # --- oylar + column chart
    r = 45
    _section_header(ws, r, 1, "Oylar bo'yicha", 4)
    months: dict[str, Counter] = defaultdict(Counter)
    for a in appeals:
        months[a["created_at"][:7]][a["type"]] += 1
    month_rows = [[m, sum(cnt.values()), cnt.get("complaint", 0), cnt.get("suggestion", 0)]
                  for m, cnt in sorted(months.items())]
    end = _small_table(ws, r + 1, 1, ["Oy", "Jami", "Shikoyat", "Taklif"], month_rows or [["—", 0, 0, 0]])
    col = BarChart()
    col.title = "Oylik dinamika"
    col.add_data(Reference(ws, min_col=3, max_col=4, min_row=r + 1, max_row=end), titles_from_data=True)
    col.set_categories(Reference(ws, min_col=1, min_row=r + 2, max_row=end))
    col.height, col.width = 7.5, 14
    ws.add_chart(col, f"G{r}")

    # --- fakultetlar (ism bilan yuborilganlar)
    fac = Counter((a["faculty"] or "").strip() for a in appeals if not a["is_anonymous"] and a["faculty"])
    if fac:
        r = max(end, 60) + 3
        _section_header(ws, r, 1, "Fakultet/guruh bo'yicha (TOP-15, ism bilan yuborilganlar)", 3)
        _small_table(ws, r + 1, 1, ["Fakultet/guruh", "Soni"], [[k, v] for k, v in fac.most_common(15)])

    for i, w in enumerate([26, 14, 14, 14, 14, 16, 18, 4], 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def build_workbook(appeals: list[dict], logs: list[dict], f: dict) -> bytes:
    wb = Workbook()
    _summary_sheet(wb.active, appeals, f)
    _appeals_sheet(wb, "Barcha murojaatlar", "Murojaatlar", appeals)
    if f["type"] == "all":
        for kind, title, name in (("complaint", "Shikoyatlar", "Shikoyatlar"), ("suggestion", "Takliflar", "Takliflar")):
            part = [a for a in appeals if a["type"] == kind]
            if part:
                _appeals_sheet(wb, title, name, part)
    if logs:
        _history_sheet(wb, logs)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
