FROM python:3.12-slim
WORKDIR /app
COPY memo.py .
RUN useradd --system --uid 10001 memo && mkdir /app/data && chown memo /app/data
USER memo
ENV MEMO_DATA_DIR=/app/data PYTHONUNBUFFERED=1
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/sante')"]
CMD ["python3", "memo.py"]
