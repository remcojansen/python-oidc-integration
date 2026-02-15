from shared.auth_provider import AuthProvider
import logging
import datetime


class AccessTokenAvailable:
    def __init__(self, auth_provider: AuthProvider):
        self._auth_provider = auth_provider

    def run_test(self):
        try:
            token = self._auth_provider.get_active_token()
            msg = f"Success: Access token is available. Current token expires at: {datetime.datetime.fromtimestamp(token.get('expires_at')).isoformat()}."
            logging.info(msg)
            return msg
        except Exception as e:
            msg = f"Error: Access token is not available. Exception: {e}"
            logging.error(msg)
            return msg
