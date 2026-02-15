import os

ISSUER_URL = os.getenv("ISSUER_URL", "")
CLIENT_ID = os.getenv("CLIENT_ID", "test-client")
CLIENT_SECRET = os.getenv("CLIENT_SECRET", "test-secret")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://localhost:5000/auth/callback")
USERNAME = os.getenv("AUTH_USERNAME", "username")
PASSWORD = os.getenv("AUTH_PASSWORD", "password")
