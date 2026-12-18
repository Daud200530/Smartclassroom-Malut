FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 user
USER user
WORKDIR /app

ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    HOST=0.0.0.0 \
    PORT=7860 \
    YOLO_CONFIG_DIR=/tmp/Ultralytics \
    DEEPFACE_HOME=/tmp/deepface

COPY --chown=user:user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn tf-keras

COPY --chown=user:user . .
RUN mkdir -p database models

EXPOSE 7860

CMD ["gunicorn", "-w", "1", "--threads", "4", "-b", "0.0.0.0:7860", "--timeout", "180", "api:app"]
