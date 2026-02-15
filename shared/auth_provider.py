import os
import base64
import hashlib
import time
import requests
from authlib.integrations.requests_client import OAuth2Session
from requests.auth import HTTPBasicAuth
from urllib.parse import parse_qs, urlparse
from playwright.sync_api import sync_playwright
from shared.config import (
    ISSUER_URL,
    CLIENT_ID,
    CLIENT_SECRET,
    REDIRECT_URI,
    USERNAME,
    PASSWORD,
)


def generate_pkce_pair():
    code_verifier = (
        base64.urlsafe_b64encode(os.urandom(40)).rstrip(b"=").decode("utf-8")
    )
    code_challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode("utf-8")).digest())
        .rstrip(b"=")
        .decode("utf-8")
    )
    return code_verifier, code_challenge


class AuthProvider:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self._session: OAuth2Session = OAuth2Session(CLIENT_ID, CLIENT_SECRET)
        self._discovery_url = f"{ISSUER_URL}/.well-known/openid-configuration"
        self._oauth_cfg = self.get_openid_configuration()
        self._code_verifier, self._code_challenge = generate_pkce_pair()

    def get_openid_configuration(self):
        response = requests.get(self._discovery_url)
        return response.json()

    def get_authorization_url(self, scope):
        authorization_endpoint = self._oauth_cfg.get("authorization_endpoint")
        url, _ = self._session.create_authorization_url(
            authorization_endpoint,
            code_challenge=self._code_challenge,
            code_challenge_method="S256",
            redirect_uri=REDIRECT_URI,
            scope=scope,
        )
        return url

    def do_login(self, authorization_url):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                ignore_https_errors=False,
                viewport={"width": 1280, "height": 720},
            )
            context.set_default_timeout(15000)
            context.set_default_navigation_timeout(30000)
            page = context.new_page()
            page.on("console", lambda msg: print(f"Console: {msg.type}: {msg.text}"))
            page.goto(authorization_url, wait_until="domcontentloaded", timeout=30000)

            username_field = page.locator('input#username, input[name="username"]')
            password_field = page.locator('input#password, input[name="password"]')
            login_button = page.locator(
                'input#kc-login, button#kc-login, input[type="submit"], button[type="submit"]'
            )

            username_field.wait_for(state="visible", timeout=10000)
            password_field.wait_for(state="visible", timeout=10000)
            login_button.first.wait_for(state="visible", timeout=10000)

            username_field.fill(USERNAME)
            password_field.fill(PASSWORD)

            login_button.first.click()

            # Wait for navigation to the redirect URI
            deadline = time.monotonic() + 30
            auth_code = None
            while time.monotonic() < deadline:
                # Wait for the page to navigate to the callback URI
                if "/auth/callback" in page.url and "code=" in page.url:
                    parsed = urlparse(page.url)
                    qs = parse_qs(parsed.query)
                    if "code" in qs:
                        auth_code = qs["code"][0]
                        break
                page.wait_for_timeout(500)
            browser.close()
            return auth_code

    def get_token_with_code(self, auth_code):
        token_endpoint = self._oauth_cfg.get("token_endpoint")
        return self._session.fetch_token(
            token_endpoint,
            grant_type="authorization_code",
            code=auth_code,
            code_verifier=self._code_verifier,
            redirect_uri=REDIRECT_URI,
        )

    def get_token_with_client_credentials(self, client_id, client_secret, scope):
        token_endpoint = self._oauth_cfg.get("token_endpoint")
        auth = HTTPBasicAuth(client_id, client_secret)
        return self._session.fetch_token(
            token_endpoint, grant_type="client_credentials", scope=scope, auth=auth
        )

    def get_active_token(self):
        token = self._session.token
        if not token:
            raise Exception(
                "No access token available. Run auth code flow first to initialize."
            )
        if token.get("expires_at") and token["expires_at"] - time.time() < 60:
            return self.refresh_token()
        return token

    def refresh_token(self):
        token_endpoint = self._oauth_cfg.get("token_endpoint")
        token = self._session.token
        if not token or not token.get("refresh_token"):
            raise Exception(
                "No refresh token available. Run auth code flow first to initialize."
            )
        return self._session.refresh_token(
            token_endpoint, refresh_token=token.get("refresh_token")
        )
