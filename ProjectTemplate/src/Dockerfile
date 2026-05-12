FROM python:3.10-slim

WORKDIR /app

# تحسين pip + تقليل مشاكل الشبكة
ENV PIP_DEFAULT_TIMEOUT=1000
ENV PIP_RETRIES=20
ENV PIP_NO_CACHE_DIR=1

# تحديث pip
RUN pip install --upgrade pip

# تحسين استقرار الشبكة (اختياري لكن مفيد)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# نسخ requirements الأول عشان caching
COPY requirements.txt .

# تثبيت torch بطريقة stable (CPU version)
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# تثبيت باقي الحزم
RUN pip install --no-cache-dir -r requirements.txt

# نسخ المشروع
COPY . .

# تشغيل السيرفر
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]