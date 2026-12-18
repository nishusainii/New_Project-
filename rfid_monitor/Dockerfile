FROM python:3.11-alpine

WORKDIR /app

# Install iputils for ICMP ping inside container
RUN apk add --no-cache iputils

COPY app.py .

EXPOSE 9099

CMD ["python", "app.py"]
