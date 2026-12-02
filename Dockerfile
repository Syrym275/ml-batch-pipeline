FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir --timeout 120 --retries 10 -r requirements.txt
COPY . .
# create the database (only loads data the first time), then run the scheduler (every 5 minutes)
CMD ["sh", "-c", "python init_db.py && python scheduler.py"]
