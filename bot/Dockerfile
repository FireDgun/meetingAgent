FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV DISPLAY=:99
ENV PULSE_SERVER=/tmp/pulse-socket

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    xvfb \
    pulseaudio \
    ffmpeg \
    libnss3 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    libxshmfence1 \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt
RUN python3 -m playwright install chromium
RUN python3 -m playwright install-deps chromium

COPY . .

# PulseAudio config for virtual audio sink
RUN mkdir -p /root/.config/pulse && \
    echo "load-module module-null-sink sink_name=virtual_speaker sink_properties=device.description=VirtualSpeaker" > /root/.config/pulse/default.pa && \
    echo "load-module module-virtual-source source_name=virtual_mic master=virtual_speaker.monitor" >> /root/.config/pulse/default.pa && \
    echo "set-default-sink virtual_speaker" >> /root/.config/pulse/default.pa && \
    echo "set-default-source virtual_mic" >> /root/.config/pulse/default.pa

# Startup script
RUN echo '#!/bin/bash\n\
Xvfb :99 -screen 0 1920x1080x24 &\n\
sleep 1\n\
pulseaudio --start --exit-idle-time=-1\n\
sleep 1\n\
exec python3 engine.py "$@"' > /app/start.sh && chmod +x /app/start.sh

ENTRYPOINT ["/app/start.sh"]
