FROM python:3.12-slim

# Google Chrome from Google's apt repo. No chromedriver install here:
# Selenium 4's selenium-manager downloads a driver matching this Chrome at runtime,
# it only needs ca-certificates + wget/curl + unzip to do so.
RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates curl wget unzip gnupg fonts-liberation \
    && install -d -m 0755 /etc/apt/keyrings \
    && wget -qO- https://dl.google.com/linux/linux_signing_key.pub \
        | gpg --dearmor -o /etc/apt/keyrings/google-chrome.gpg \
    && echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" \
        > /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update && apt-get install -y --no-install-recommends google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV HEADLESS=1 \
    PYTHONUNBUFFERED=1

CMD ["pytest", "-n", "auto"]
