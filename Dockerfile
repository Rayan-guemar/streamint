FROM python:3.13-slim
WORKDIR /app
RUN apt-get update && apt-get install -y ffmpeg
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m streamint
RUN mkdir -p /app/media /app/staticfiles && chown -R streamint:streamint /app
USER streamint
EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate && python manage.py collectstatic --noinput && daphne -b 0.0.0.0 -p 8000 streamint.asgi:application"]
