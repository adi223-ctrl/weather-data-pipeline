
FROM python:3.12

# Working directory inside the container
WORKDIR /app

# Copy the requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the source code
COPY src/ ./src/

# Move into the source folder
WORKDIR /app/src

# Start the application
CMD ["python", "main.py"]