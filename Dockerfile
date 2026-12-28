FROM ubuntu:22.04
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
    fortune-mod fortunes cowsay netcat-openbsd \
 && rm -rf /var/lib/apt/lists/*
ENV PATH="/usr/games:${PATH}"
WORKDIR /app
COPY wisecow.sh .
RUN chmod +x wisecow.sh && useradd -m wisecow && chown -R wisecow /app
USER wisecow
EXPOSE 4499
CMD ["./wisecow.sh"]
