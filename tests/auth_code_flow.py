from shared.auth_provider import AuthProvider
import logging
import datetime

SCOPES = ["openid"]


class AuthCodeFlow:
    def __init__(self, auth_provider: AuthProvider):
        self._auth_provider = auth_provider

    def run_test(self):
        try:
            authorization_url = self._auth_provider.get_authorization_url(SCOPES)
            logging.debug(f"Authorization URL obtained: {authorization_url}")
            code = self._auth_provider.do_login(authorization_url)
            logging.debug(f"Authorization code obtained: {code}")
            token = self._auth_provider.get_token_with_code(code)
            logging.debug(f"Access token obtained: {token}")
            msg = f"Success: Authorization code flow succeeded. Current token expires at: {datetime.datetime.fromtimestamp(token.get('expires_at')).isoformat()}."
            logging.info(msg)
            return msg

        except Exception as e:
            msg = f"Error: Authorization code flow failed with exception {e}"
            logging.error(msg)
            return msg
