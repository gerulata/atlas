# The benchmark on Linux x86_64, with every tool except Atlas's GPU layout (no GPU in the
# container). Data and results live outside the image:
#
#   docker build -t atlas-benchmarks .
#   mkdir -p data results
#   docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/data:/bench/data" -v "$PWD/results:/bench/results" \
#     atlas-benchmarks run --tier small+
#   docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/data:/bench/data" -v "$PWD/results:/bench/results" \
#     atlas-benchmarks report
#
# Give Docker enough memory for the tier: 16 GB for small, 64 GB for medium.
FROM ubuntu:24.04@sha256:261d8cb462e9e7dba34577fd5e443220b1d9cc650157958bbab4523a5c5124e2

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl binutils xz-utils bzip2 git \
 && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.13.8 /uv /usr/local/bin/uv

WORKDIR /bench
COPY pyproject.toml uv.lock ./
ENV UV_PYTHON_INSTALL_DIR=/opt/python UV_LINK_MODE=copy
RUN uv sync --frozen --no-install-project --python 3.13

COPY tools tools
COPY bench/runners/gephi bench/runners/gephi
RUN tools/fetch.sh jdk gephi graph-tool && rm -f .cache/*.tar.gz

COPY . .
RUN uv sync --frozen --python 3.13 && mkdir -p work && chmod 1777 work
ENV MPLCONFIGDIR=/tmp/matplotlib HOME=/tmp

ENTRYPOINT ["/bench/.venv/bin/bench"]
CMD ["--help"]
