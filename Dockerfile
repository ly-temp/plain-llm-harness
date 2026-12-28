FROM ubuntu:latest

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-pip ca-certificates

WORKDIR /app
COPY . /app

CMD ["sh", "sh/start.sh"]