FROM ubuntu:latest

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-pip ca-certificates

WORKDIR /app
COPY --chown=appuser:appuser . /app

USER appuser
CMD ["sh", "sh/start.sh"]