FROM python:3.11-slim

WORKDIR /app

# Install CPU-only torch first to avoid 419MB GPU download
RUN pip install --no-cache-dir --timeout=300 \
    torch==2.2.2 --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir --timeout=300 -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
