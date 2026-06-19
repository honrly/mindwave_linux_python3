FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    bluetooth \
    bluez \
    bluez-tools \
    rfkill \
    python3-serial \
    && rm -rf /var/lib/apt/lists/*

RUN pip install pyserial

WORKDIR /app

COPY main.py .

CMD ["python3", "main.py"]
