FROM python:3.11-slim
WORKDIR /app
COPY src/ .
RUN pip install --no-cache-dir -r requirements.txt
ENV APP_ENV=production DATABASE=/data/hms.sqlite
EXPOSE 8000
CMD ["sh", "-c", "[ -f $DATABASE ] || python seed.py; waitress-serve --port=8000 wsgi:app"]