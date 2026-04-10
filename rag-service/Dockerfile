FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
# Install CPU-only torch first from PyTorch's own index — much smaller than the default GPU build
RUN pip install --no-cache-dir --timeout=300 \
    torch==2.2.2 --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir --timeout=300 -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
