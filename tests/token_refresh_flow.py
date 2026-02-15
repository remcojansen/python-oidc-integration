from shared.auth_provider import AuthProvider
import logging
import datetime


class TokenRefreshFlow:
    def __init__(self, auth_provider: AuthProvider):
        self._auth_provider = auth_provider

    def run_test(self):
        try:
            token = self._auth_provider.refresh_token()
            msg = f"Success: Token refresh flow succeeded. New token expires at: {datetime.datetime.fromtimestamp(token.get('expires_at')).isoformat()}."
            logging.info(msg)
            return msg
        except Exception as e:
            msg = f"Error: Token refresh flow failed with exception {e}"
            logging.error(msg)
            return msg
