FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# doctr + FastAPI + upload + PDF support
RUN pip install "python-doctr[torch]" fastapi uvicorn python-multipart pypdfium2
RUN pip install --no-cache-dir matplotlib

COPY main.py .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
