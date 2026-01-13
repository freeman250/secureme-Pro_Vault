FROM python:3.12-slim

WORKDIR /app

# Install deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the whole app (templates/, static/, app.py, etc.)
COPY . .

EXPOSE 5000

# Run with gunicorn (better than Flask dev server in containers)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]


