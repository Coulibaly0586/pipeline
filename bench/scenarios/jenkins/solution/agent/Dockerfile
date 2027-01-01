FROM jenkins/ssh-agent:9.11.0-jdk21
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pytest git \
 && rm -rf /var/lib/apt/lists/*
