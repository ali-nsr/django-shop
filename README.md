# فروشگاه آنلاین با جنگو

یک وبسایت فروشگاه آنلاین کامل با قابلیت‌های پیشرفته، پیاده‌سازی شده با جنگو و داکر.

## ✨ ویژگی‌های اصلی

- 🛍️ سیستم مدیریت محصولات با دسته‌بندی و تگ
- 🔐 احراز هویت با شماره موبایل و ارسال کد
- 👤 پنل کاربری پیشرفته برای مشتریان
- 📝 سیستم وبلاگ کامل
- 🛒 سبد خرید و ثبت سفارش
- 🎫 سیستم کوپن و تخفیف
- 💳 پرداخت آنلاین
- 📦 مدیریت گارانتی محصولات

## 🛠️ فناوری‌های استفاده شده

- **Backend:** Django
- **Database:** PostgreSQL
- **Task Queue:** Celery with Redis
- **Caching:** Redis
- **Containerization:** Docker, Docker Compose
- **Authentication:** OTP via SMS
- **Payment Gateway:** (درگاه پرداخت مورد استفاده)

## 🚀 راه‌اندازی پروژه

### پیش‌نیازها

- Docker
- Docker Compose

### نصب و اجرا

1. کلون کردن ریپوزیتوری:
```bash
git clone https://github.com/ali-nsr/django-shop.git
cd django-shop
```

2. اجرای پروژه با داکر:
```bash
docker-compose up -d --build
```


3. ایجاد ادمین:
```bash
docker-compose exec -it django sh -c "python manage.py createsuperuser"
```

پروژه در حال حاضر در آدرس `http://127.0.0.1:8000` در دسترس است.

## 📁 ساختار پروژه


## ⚙️ تنظیمات محیطی

متغیرهای محیطی ضروری برای اجرای پروژه:

SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=your_db_name
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=db
DB_PORT=5432

REDIS_URL=redis://redis:6379/0

CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/1

SMS_API_KEY=your-sms-api-key
PAYMENT_GATEWAY_API=your-payment-gateway-api

## 📦 سرویس‌های در حال اجرا

- **Web:** Django application (Port 8000)
- **DB:** PostgreSQL database (Port 5432)
- **Redis:** Caching and task broker (Port 6379)
- **Celery Worker:** Background task processing
- **Celery Beat:** Scheduled tasks

## 🔧 مدیریت پروژه

### دستورات مفید

- مشاهده لاگ‌ها: `docker-compose logs -f`
- توقف پروژه: `docker-compose down`
- بازسازی کانتینرها: `docker-compose up -d --build`


## 📄 مجوز

این پروژه تحت مجوز MIT منتشر شده است. برای اطلاعات بیشتر فایل `LICENSE` را مطالعه کنید.

## 📞 پشتیبانی

در صورت وجود هرگونه سوال یا مشکل، می‌توانید از طریق Issues گیتهاب با من در ارتباط باشید.

---

**توسعه داده شده با ❤️ توسط [ali-nsr]**
