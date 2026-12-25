# syntax=docker/dockerfile:1
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    MEMO_HOST=0.0.0.0 MEMO_PORT=8080 MEMO_DATA_DIR=/data
WORKDIR /app
COPY memo.py .
RUN useradd --system --uid 10001 memo && install -d -o 10001 /data
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/sante', timeout=2)"]
CMD ["python", "memo.py"]
