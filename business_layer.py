import os
from typing import Optional

from bidi.algorithm import get_display
from arabic_reshaper import reshape
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from data_layer import DatabaseManager


# -----------------------------
# ابزار متن راست‌به‌چپ + اعداد فارسی
# -----------------------------
_FA_DIGIT_MAP = str.maketrans({
    "0": "۰", "1": "۱", "2": "۲", "3": "۳", "4": "۴",
    "5": "۵", "6": "۶", "7": "۷", "8": "۸", "9": "۹",
    ",": "٬",  # U+066C Arabic Thousands Separator
    ".": "٫",  # U+066B Arabic Decimal Separator
    "-": "−",  # U+2212 Minus Sign (زیباتر از hyphen)
})

def to_fa_digits(s) -> str:
    return str(s).translate(_FA_DIGIT_MAP)

def format_fa_number(value: float, decimals: int = 0) -> str:
    # ابتدا با کاما گروه‌بندی کنیم، بعد به فارسی تبدیل
    fmt = f"{{:,.{decimals}f}}"
    en = fmt.format(float(value))
    return to_fa_digits(en)

def prepare_rtl(text: str) -> str:
    """
    اتصال و راست‌به‌چپ‌سازی. قبلش عددها را فارسی کنیم تا در متن هم درست بیفتد.
    """
    if text is None:
        return ""
    try:
        # اول اعداد را فارسی کن
        txt = to_fa_digits(str(text))
        # بعد reshape و bidi
        return get_display(reshape(txt))
    except Exception:
        return str(text)


# -----------------------------
# انتخاب و ثبت فونت فارسی از سیستم/پروژه
# -----------------------------
class FontResolver:
    CANDIDATE_FILES = [
        "Vazirmatn-Regular.ttf",
        "NotoNaskhArabic-Regular.ttf",
        "NotoSansArabic-Regular.ttf",
    ]
    SYSTEM_FONT_DIRS = [
        # macOS
        "/System/Library/Fonts",
        "/Library/Fonts",
        os.path.expanduser("~/Library/Fonts"),
        # Windows
        r"C:\Windows\Fonts",
        # Linux
        "/usr/share/fonts",
        "/usr/local/share/fonts",
        os.path.expanduser("~/.local/share/fonts"),
        os.path.expanduser("~/.fonts"),
    ]
    REGISTERED_NAME = "AppRTL"

    @staticmethod
    def project_fonts_dir() -> str:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        fdir = os.path.join(base_dir, "fonts")
        os.makedirs(fdir, exist_ok=True)
        return fdir

    @classmethod
    def _attempt_register(cls, path: str) -> bool:
        try:
            if os.path.exists(path) and os.path.isfile(path):
                pdfmetrics.registerFont(TTFont(cls.REGISTERED_NAME, path))
                return True
        except Exception:
            pass
        return False

    @classmethod
    def resolve_font(cls) -> str:
        # 1) کنار پروژه
        pdir = cls.project_fonts_dir()
        for fname in cls.CANDIDATE_FILES:
            if cls._attempt_register(os.path.join(pdir, fname)):
                return cls.REGISTERED_NAME
        # 2) مسیرهای سیستم با همین نام‌ها
        for root in cls.SYSTEM_FONT_DIRS:
            for fname in cls.CANDIDATE_FILES:
                if cls._attempt_register(os.path.join(root, fname)):
                    return cls.REGISTERED_NAME
        # 3) جست‌وجوی گسترده برای خانواده‌های Noto/Vazirmatn
        try:
            for root in cls.SYSTEM_FONT_DIRS:
                for dirpath, _, files in os.walk(root):
                    for f in files:
                        low = f.lower()
                        if ("vazirmatn" in low or "noto" in low) and low.endswith(".ttf"):
                            if cls._attempt_register(os.path.join(dirpath, f)):
                                return cls.REGISTERED_NAME
        except Exception:
            pass

        raise FileNotFoundError(
            "هیچ فونت فارسی یافت نشد. یکی از این فایل‌ها را در پوشهٔ پروژه قرار دهید: "
            "fonts/Vazirmatn-Regular.ttf یا NotoNaskhArabic-Regular.ttf یا NotoSansArabic-Regular.ttf "
            "یا این خانواده‌ها را روی سیستم نصب کنید."
        )


# -----------------------------
# لایهٔ کسب‌وکار فاکتور
# -----------------------------
class InvoiceProcessor:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.font_name = FontResolver.resolve_font()  # اگر پیدا نشود Exception می‌دهد

    # ---------- اعتبارسنجی ----------
    @staticmethod
    def calculate_credit(unit_price: float, quantity: float, debit: float) -> float:
        return (unit_price * quantity) - debit

    def validate_inputs(self, debit, credit, unit_price, quantity, unit: str, description: str):
        try:
            debit = float(debit) if debit not in (None, "") else 0.0
            unit_price = float(unit_price)
            quantity = float(quantity)
            credit = float(credit) if credit not in (None, "") else self.calculate_credit(unit_price, quantity, debit)

            if not isinstance(unit, str) or not unit.strip():
                raise ValueError("واحد نمی‌تواند خالی باشد!")
            if not isinstance(description, str) or not description.strip():
                raise ValueError("شرح نمی‌تواند خالی باشد!")
            if unit_price < 0 or quantity < 0:
                raise ValueError("قیمت و تعداد نمی‌توانند منفی باشند!")

            return debit, credit, unit_price, quantity, unit.strip(), description.strip()
        except ValueError as e:
            raise ValueError(f"خطا در ورودی‌ها: {e}")

    # ---------- دیتابیس ----------
    def add_invoice(
        self,
        customer_name, address, invoice_number, date,
        debit, credit, unit_price, quantity, unit, description,
        description_end, cart_number, iban,
    ):
        debit, credit, unit_price, quantity, unit, description = self.validate_inputs(
            debit, credit, unit_price, quantity, unit, description
        )
        self.db_manager.insert_invoice(
            customer_name=customer_name,
            address=address,
            invoice_number=invoice_number,
            date=date,
            debit=debit,
            credit=credit,
            unit_price=unit_price,
            quantity=quantity,
            unit=unit,
            description=description,
            description_end=description_end,
            cart_number=cart_number,
            iban=iban,
        )

    # ---------- PDF ----------
    def _set_font(self, c: canvas.Canvas, size: int):
        c.setFont(self.font_name, size)

    def generate_invoice(self, invoice_number: str):
        self.generate_invoice_pdf(invoice_number)

    def generate_invoice_pdf(self, invoice_number: str):
        invoice_data = self.db_manager.fetch_invoice_by_number(invoice_number)
        if not invoice_data:
            raise ValueError("فاکتور مورد نظر در دیتابیس پیدا نشد.")

        c = canvas.Canvas(f"invoice_{invoice_number}.pdf", pagesize=A4)
        width, height = A4

        # عنوان
        self._set_font(c, 16)
        c.drawRightString(width - 250, height - 50, prepare_rtl("فاکتور فروش"))

        # اطلاعات مشتری
        customer_info = invoice_data[0]
        # (id, customer_name, address, invoice_number, date, debit, credit,
        #  unit_price, quantity, unit, description, description_end, iban, cart_number)
        try:
            (_id, customer_name, address, _inv, date, _debit, _credit,
             _unit_price, _quantity, _unit, _description,
             description_end, iban, cart_number) = customer_info
        except Exception:
            description_end = customer_info[-3] if len(customer_info) >= 3 else ""
            iban = customer_info[-2] if len(customer_info) >= 2 else ""
            cart_number = customer_info[-1] if len(customer_info) >= 1 else ""
            customer_name = str(customer_info[1]) if len(customer_info) > 1 else ""
            address = str(customer_info[2]) if len(customer_info) > 2 else ""
            date = str(customer_info[4]) if len(customer_info) > 4 else ""

        # سربرگ با اعداد فارسی
        self._set_font(c, 12)
        c.drawRightString(width - 50, height - 90,  prepare_rtl(f"نام خریدار: {customer_name}"))
        c.drawRightString(width - 50, height - 110, prepare_rtl(f"آدرس: {address}"))
        c.drawRightString(width - 50, height - 130, prepare_rtl(f"شماره فاکتور: {to_fa_digits(invoice_number)}"))
        c.drawRightString(width - 50, height - 150, prepare_rtl(f"تاریخ: {to_fa_digits(date)}"))

        # جدول اقلام
        table_data = [[
            prepare_rtl("بستانکار"),
            prepare_rtl("بدهکار"),
            prepare_rtl("قیمت واحد"),
            prepare_rtl("تعداد"),
            prepare_rtl("واحد"),
            prepare_rtl("شرح"),
            prepare_rtl("ردیف"),
        ]]

        total_payment = 0.0
        row_num = 1

        for row in invoice_data:
            _, _, _, _, _, debit, credit, unit_price, quantity, unit, description, *_ = row

            # اعداد فارسی شده
            fa_credit     = format_fa_number(credit, 0)
            fa_debit      = format_fa_number(debit, 0)
            fa_unit_price = format_fa_number(unit_price, 0)
            fa_quantity   = format_fa_number(quantity, 0)

            table_data.append([
                fa_credit,
                fa_debit,
                fa_unit_price,
                fa_quantity,
                prepare_rtl(to_fa_digits(unit)),
                prepare_rtl(to_fa_digits(description)),
                to_fa_digits(str(row_num)),
            ])

            total_payment += (float(debit) - float(credit))
            row_num += 1

        table = Table(table_data, colWidths=[80, 80, 80, 60, 60, 150, 40])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ('BACKGROUND', (0, 1), (0, -1), colors.lemonchiffon),
            ('BACKGROUND', (1, 1), (-1, -1), colors.lightblue),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("FONTNAME", (0, 0), (-1, -1), self.font_name),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("BOX", (0, 0), (-1, -1), 1, colors.black),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ]))

        # رسم جدول
        table.wrapOn(c, width - 100, height)
        table.drawOn(c, 10, height - 500)

        # پایین فاکتور (متن‌ها و اعداد فارسی)
        self._set_font(c, 12)
        c.drawRightString(width - 50, height - 560, prepare_rtl(f"توضیحات: {description_end or ''}"))
        c.drawRightString(width - 50, height - 580, prepare_rtl(f"شماره کارت: {to_fa_digits(cart_number or '')}"))
        c.drawRightString(width - 50, height - 600, prepare_rtl(f"شماره شبا: {to_fa_digits(iban or '')}"))

        # جمع کل با اعداد فارسی
        fa_total = format_fa_number(total_payment, 0)
        c.drawRightString(width - 350, height - 530, prepare_rtl(f"جمع کل مانده حساب : {fa_total} ریال"))

        c.save()
        print(f"فاکتور {invoice_number} با موفقیت ایجاد شد!")
