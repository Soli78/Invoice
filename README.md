# Invoice Generator (نرم‌افزار تولید فاکتور)

**English:**  
A Python-based desktop application for creating and exporting professional invoices.  
The app allows users to input client and product details, store them in a local SQLite database,  
and export the final invoice as a **PDF file** with proper formatting.

**فارسی:**  
یک نرم‌افزار دسکتاپی با پایتون برای **ایجاد و خروجی گرفتن فاکتورهای حرفه‌ای**.  
کاربر می‌تواند اطلاعات مشتری و محصولات را وارد کند، آن‌ها را در دیتابیس محلی SQLite ذخیره نماید،  
و در نهایت فاکتور را به صورت **فایل PDF** خروجی بگیرد.

---

## Features (ویژگی‌ها)

**English:**
- User-friendly interface built with **Tkinter**
- Store clients and products in **SQLite database**
- Export invoice to **PDF** (using ReportLab)
- Supports **Persian/RTL text rendering** (via `arabic-reshaper` & `python-bidi`)
- Includes images/icons for better UI

**فارسی:**
- رابط کاربری ساده و کاربرپسند با **Tkinter**
- ذخیره اطلاعات مشتریان و محصولات در **SQLite**
- خروجی فاکتور به **PDF** (با کتابخانه ReportLab)
- پشتیبانی از متن فارسی (RTL) با `arabic-reshaper` و `python-bidi`
- پشتیبانی از آیکن‌ها و تصاویر در محیط برنامه

---

## Screenshots (تصاویر محیط برنامه)

## Screenshots (تصاویر محیط برنامه)

![Invoice Screenshot 1](screenshots/screenshot1.png)
![Invoice Screenshot 2](screenshots/screenshot2.png)
![Invoice Screenshot 3](screenshots/screenshot3.png)
![Invoice Screenshot 4](screenshots/screenshot4.png)


---

## How to Run (نحوه اجرا)

**English:**
```bash
# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate    # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python main.py

# ایجاد محیط مجازی (پیشنهادی)
python -m venv venv
source venv/bin/activate    # روی ویندوز: venv\Scripts\activate

# نصب پیش‌نیازها
pip install -r requirements.txt

# اجرای برنامه
python main.py

InvoiceApp/
├── main.py              # main application (UI & logic)
├── business_layer.py    # business logic & validation
├── data_layer.py        # SQLite database operations
├── requirements.txt     # dependencies
├── README.md            # this file
├── .gitignore
├── screenshot1.png
├── screenshot2.png
├── screenshot3.png
└── screenshot4.png

