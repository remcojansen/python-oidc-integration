from shared.auth_provider import AuthProvider
import logging


class OpenIdConfiguration:
    def __init__(self, auth_provider: AuthProvider):
        self._auth_provider = auth_provider

    def run_test(self):
        try:
            config = self._auth_provider.get_openid_configuration()
        except Exception as e:
            msg = (
                f"Error: OpenID discovery document retrieval failed with exception {e}"
            )
            logging.error(msg)
            return msg

        if config and "issuer" in config:
            msg = "Success: OpenID discovery document retrieved."
            logging.info(msg)
            return msg
        else:
            msg = f"Error: OpenID discovery document retrieval failed. Configuration: {config}"
            logging.error(msg)
            return msg
