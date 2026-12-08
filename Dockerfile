FROM python:3.13-slim

LABEL org.opencontainers.image.source=https://github.com/WarpFoxHub/vehicle_for_practising_DevOps


RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

WORKDIR /webapp

RUN useradd --create-home --uid 10001 appuser

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
&& pip uninstall -y pip

ARG APP_VERSION=dev
ARG GIT_SHA=unknown
ENV APP_VERSION=$APP_VERSION GIT_SHA=$GIT_SHA


COPY . .

USER appuser


ENV PORT=8000
EXPOSE 8000
CMD ["python", "-m", "app.main"]