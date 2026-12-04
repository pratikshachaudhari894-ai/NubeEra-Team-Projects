FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y ffmpeg git curl unzip ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# Install Deno
ENV DENO_INSTALL=/usr/local

RUN curl -fsSL https://deno.land/install.sh | sh

# Configure pip
ENV PIP_DEFAULT_TIMEOUT=600
ENV PIP_RETRIES=10

# Upgrade pip
RUN python -m pip install --upgrade pip

# Install CPU-only PyTorch
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install torch --index-url https://download.pytorch.org/whl/cpu

# Copy requirements
COPY requirements.txt .

# Install remaining dependencies
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

# Copy project files
COPY . .

# Create output directory
RUN mkdir -p output

ENV PYTHONUNBUFFERED=1

ENV AUDIO_URL=https://raw.githubusercontent.com/openai/whisper/main/tests/jfk.flac

# Run complete pipeline
CMD ["sh", "-c", "python download.py && python transcribe.py && python generate_report.py"]