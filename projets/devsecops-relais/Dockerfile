# Dockerfile volontairement mal écrit : projet final DevSecOps
FROM python:3.9
ADD . /app
WORKDIR /app
RUN pip install -r requirements.txt
EXPOSE 8000
CMD python relais.py
