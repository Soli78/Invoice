import tkinter as tk
from tkinter import messagebox
from business_layer import InvoiceProcessor
from data_layer import DatabaseManager


class InvoiceApp:
    def __init__(self):
        # لایهٔ داده و بیزنس
        self.db_manager = DatabaseManager()
        self.processor = InvoiceProcessor(self.db_manager)

        # پنجره
        self.screen = tk.Tk()
        self.screen.title("Invoice Automation")
        self.screen.geometry('560x720')

        # ===== فرم ورودی‌ها =====
        row = 0

        # اطلاعات سربرگ فاکتور
        tk.Label(self.screen, text="نام خریدار:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.customer_name_entry = tk.Entry(self.screen, width=40)
        self.customer_name_entry.grid(row=row, column=1, padx=6, pady=6); row += 1

        tk.Label(self.screen, text="آدرس:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.address_entry = tk.Entry(self.screen, width=40)
        self.address_entry.grid(row=row, column=1, padx=6, pady=6); row += 1

        tk.Label(self.screen, text="شماره فاکتور:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.invoice_number_entry = tk.Entry(self.screen, width=20)
        self.invoice_number_entry.grid(row=row, column=1, padx=6, pady=6, sticky="w"); row += 1

        tk.Label(self.screen, text="تاریخ (YYYY-MM-DD):").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.date_entry = tk.Entry(self.screen, width=20)
        self.date_entry.grid(row=row, column=1, padx=6, pady=6, sticky="w"); row += 1

        # ردیف کالا/خدمت
        sep1 = tk.Label(self.screen, text="— مشخصات ردیف —", fg="gray")
        sep1.grid(row=row, column=0, columnspan=2, pady=(12, 6)); row += 1

        tk.Label(self.screen, text="بدهکار:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.debit_entry = tk.Entry(self.screen, width=20)
        self.debit_entry.grid(row=row, column=1, padx=6, pady=6, sticky="w"); row += 1

        tk.Label(self.screen, text="بستانکار (اختیاری):").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.credit_entry = tk.Entry(self.screen, width=20)
        self.credit_entry.grid(row=row, column=1, padx=6, pady=6, sticky="w"); row += 1

        tk.Label(self.screen, text="قیمت واحد:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.unit_price_entry = tk.Entry(self.screen, width=20)
        self.unit_price_entry.grid(row=row, column=1, padx=6, pady=6, sticky="w"); row += 1

        tk.Label(self.screen, text="تعداد:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.quantity_entry = tk.Entry(self.screen, width=20)
        self.quantity_entry.grid(row=row, column=1, padx=6, pady=6, sticky="w"); row += 1

        tk.Label(self.screen, text="واحد:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.unit_entry = tk.Entry(self.screen, width=20)
        self.unit_entry.grid(row=row, column=1, padx=6, pady=6, sticky="w"); row += 1

        tk.Label(self.screen, text="شرح:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.description_entry = tk.Entry(self.screen, width=40)
        self.description_entry.grid(row=row, column=1, padx=6, pady=6); row += 1

        # فیلدهایی که می‌خواستی به فاکتور اضافه شود
        sep2 = tk.Label(self.screen, text="— فیلدهای پایانی فاکتور —", fg="gray")
        sep2.grid(row=row, column=0, columnspan=2, pady=(12, 6)); row += 1

        tk.Label(self.screen, text="توضیحات پایانی:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.description_end_entry = tk.Entry(self.screen, width=40)
        self.description_end_entry.grid(row=row, column=1, padx=6, pady=6); row += 1

        tk.Label(self.screen, text="شماره کارت:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.CartNumber_entry = tk.Entry(self.screen, width=28)  # نام همانی که قبلاً داشتی
        self.CartNumber_entry.grid(row=row, column=1, padx=6, pady=6, sticky="w"); row += 1

        tk.Label(self.screen, text="شماره شبا:").grid(row=row, column=0, sticky="e", padx=6, pady=6)
        self.iban_entry = tk.Entry(self.screen, width=28)
        self.iban_entry.grid(row=row, column=1, padx=6, pady=6, sticky="w"); row += 1

        # ===== دکمه‌ها =====
        btn_frame = tk.Frame(self.screen)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=(14, 10)); row += 1

        add_btn = tk.Button(btn_frame, text="اضافه کردن ردیف به دیتابیس", command=self.add_invoice, width=28)
        add_btn.pack(side="left", padx=6)

        gen_btn = tk.Button(btn_frame, text="Generate PDF", command=self.generate_pdf, width=18)
        gen_btn.pack(side="left", padx=6)

        # اجرا
        self.screen.mainloop()

    def add_invoice(self):
        try:
            # جمع‌آوری ورودی‌ها
            customer_name = self.customer_name_entry.get().strip()
            address = self.address_entry.get().strip()
            invoice_number = self.invoice_number_entry.get().strip()
            date = self.date_entry.get().strip()

            debit = self.debit_entry.get().strip()
            credit = self.credit_entry.get().strip()
            unit_price = self.unit_price_entry.get().strip()
            quantity = self.quantity_entry.get().strip()
            unit = self.unit_entry.get().strip()
            description = self.description_entry.get().strip()

            description_end = self.description_end_entry.get().strip()
            cart_number = self.CartNumber_entry.get().strip()
            iban = self.iban_entry.get().strip()

            # اعتبارهای اولیهٔ ساده
            if not customer_name or not invoice_number or not date:
                messagebox.showerror("خطا", "نام خریدار، شماره فاکتور و تاریخ الزامی هستند.")
                return

            # افزودن به دیتابیس (validate داخل business_layer انجام می‌شود)
            self.processor.add_invoice(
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
                iban=iban
            )

            messagebox.showinfo("موفق", "ردیف فاکتور با موفقیت ذخیره شد.")

            # پاک‌سازی فرم بعد از موفقیت
            self.debit_entry.delete(0, tk.END)
            self.credit_entry.delete(0, tk.END)
            self.unit_price_entry.delete(0, tk.END)
            self.quantity_entry.delete(0, tk.END)
            self.unit_entry.delete(0, tk.END)
            self.description_entry.delete(0, tk.END)
            self.description_end_entry.delete(0, tk.END)
            self.CartNumber_entry.delete(0, tk.END)
            self.iban_entry.delete(0, tk.END)

        except Exception as e:
            messagebox.showerror("خطا", f"خطا در اضافه کردن ردیف: {e}")

    def generate_pdf(self):
        try:
            invoice_number = self.invoice_number_entry.get().strip()
            if not invoice_number:
                messagebox.showerror("خطا", "شماره فاکتور را وارد کنید.")
                return

            self.processor.generate_invoice(invoice_number)
            messagebox.showinfo("موفق", f"PDF فاکتور {invoice_number} تولید شد (در کنار فایل‌های پروژه).")

        except Exception as e:
            messagebox.showerror("خطا", f"خطا در تولید فاکتور: {e}")


if __name__ == "__main__":
    InvoiceApp()
