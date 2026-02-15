# Use official Python image
FROM python:3.14-slim

# Set work directory
WORKDIR /app


# Copy requirements and install
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
	&& python -m playwright install chromium --with-deps

# Copy app code
COPY . .

# Expose port
EXPOSE 5000

# Run the app
CMD ["python", "app.py"]
