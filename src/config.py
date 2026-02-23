import os

JWT_SECRECT_KEY = "b6jhK0ANac3OgJtUdnUyuUPI5jcBcCf4C8gmGHwi5u4Xy4ZUIAtCReUiw2qcxg8"
JWT_ISSUER = "https://anestic.com:51444"
#JWT_ISSUER = "https://anestic.com"

basedir = os.path.abspath(os.path.dirname(__file__))

# Enable debug mode, that will refresh the page when you make changes.
DEBUG = True

# Connect to the MYSQL database
# Use host.docker.internal when running in Docker (works on macOS, Linux, Windows)
# Otherwise use localhost
if os.path.exists('/.dockerenv'):
    # We're in Docker, use host.docker.internal to access host MySQL
    SQLALCHEMY_DATABASE_URI = 'mysql://root:@host.docker.internal:3306/syphilis'
else:
    # Not in Docker, use localhost
    SQLALCHEMY_DATABASE_URI = 'mysql://root:@localhost:3306/syphilis'

# Remote database (commented out)
# SQLALCHEMY_DATABASE_URI = 'mysql://root:@localhost:3306/syphilis'

# Turn off the Flask-SQLAlchemy event system and warning
SQLALCHEMY_TRACK_MODIFICATIONS = False

SQLALCHEMY_ENGINE_OPTIONS = {
    "pool_pre_ping": True,
    "pool_recycle": 28000,
}
