# Solution de référence du projet final Docker (le cours n'en donne pas : le banc en a une)
FROM python:3.12-slim
WORKDIR /app
RUN useradd --system --uid 10001 memo && install -d -o memo /app/data
COPY memo.py .
USER memo
ENV MEMO_DATA_DIR=/app/data PYTHONUNBUFFERED=1
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/sante')"]
CMD ["python3", "memo.py"]
