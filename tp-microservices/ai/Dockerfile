FROM python:3.11-slim-bookworm@sha256:ef56ae98435cc40d8a27020b0b32a9941515acd5840f0fba34858bb34dd362d1

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    MPLCONFIGDIR=/tmp/matplotlib \
    TF_CPP_MIN_LOG_LEVEL=2 \
    OMP_NUM_THREADS=2 \
    TF_NUM_INTRAOP_THREADS=2 \
    TF_NUM_INTEROP_THREADS=2

RUN apt-get update \
    && apt-get install -y --no-install-recommends git build-essential libgomp1 ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# CPU wheels also avoid downloading NVIDIA/CUDA libraries on x86 laptops.
RUN pip install --no-cache-dir torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
COPY ai/requirements.txt /opt/requirements.txt
RUN pip install --no-cache-dir -r /opt/requirements.txt \
    && python -m ipykernel install --name ai4industry --display-name "Python (AI4Industry)"

RUN useradd --create-home --uid 1000 student \
    && mkdir -p /artifacts \
    && chown student:student /artifacts
COPY ai/jupyter_server_config.py /etc/jupyter/jupyter_server_config.py
WORKDIR /workspace
# Production has an embedded copy; the development bind mount replaces it.
COPY --chown=student:student workspace/ /workspace/
USER student
EXPOSE 8888
CMD ["jupyter", "lab"]
