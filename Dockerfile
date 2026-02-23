# Using lightweight alpine image
FROM python:3.12.3-alpine

# Installing packages
COPY requirements.txt requirements.txt
RUN apk update
RUN apk add pkgconfig
RUN apk add --no-cache gcc musl-dev mariadb-connector-c-dev 
RUN pip install --no-cache-dir -r requirements.txt

# Defining working directory and adding source code
WORKDIR /usr/src/app
COPY . .

# Install API dependencies
RUN pipenv install --system --deploy

# Make bootstrap.sh executable
RUN chmod +x /usr/src/app/bootstrap.sh

# Start app
EXPOSE 5001
ENTRYPOINT ["/usr/src/app/bootstrap.sh"]