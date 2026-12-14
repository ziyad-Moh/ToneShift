import os
import requests


class ToneShiftClient:

    def __init__(self):

        self.base_url = os.environ.get(
            "TONESHIFT_API_URL",
            ""
        ).rstrip("/")

        self.token = os.environ.get(
            "TONESHIFT_API_TOKEN",
            ""
        )

        self.timeout = 900

        if not self.base_url or not self.token:

            raise RuntimeError(
                "ToneShift backend configuration is missing."
            )

        self.headers = {
            "X-API-Token": self.token
        }

    def request(self, method, endpoint, payload=None):

        try:

            response = requests.request(
                method=method,
                url=self.base_url + endpoint,
                headers=self.headers,
                json=payload,
                timeout=self.timeout
            )

            if not response.ok:

                try:
                    detail = response.json().get(
                        "detail",
                        "Backend request failed."
                    )
                except ValueError:
                    detail = "Backend request failed."

                raise RuntimeError(str(detail))

            return response.json()

        except requests.Timeout as error:

            raise RuntimeError(
                "The backend request timed out."
            ) from error

        except requests.ConnectionError as error:

            raise RuntimeError(
                "The ToneShift backend is unavailable."
            ) from error

    def health(self):

        return self.request(
            "GET",
            "/health"
        )

    def start(self, message):

        return self.request(
            "POST",
            "/conversation/start",
            {"message": message}
        )

    def message(self, session_id, message):

        return self.request(
            "POST",
            "/conversation/message",
            {
                "session_id": session_id,
                "message": message
            }
        )

    def confirm(self, session_id, approved):

        if type(approved) is not bool:

            raise ValueError(
                "Confirmation must be Boolean."
            )

        return self.request(
            "POST",
            "/conversation/confirm",
            {
                "session_id": session_id,
                "approved": approved
            }
        )

    def generate(self, session_id):

        return self.request(
            "POST",
            "/conversation/generate",
            {"session_id": session_id}
        )

    def state(self, session_id):

        return self.request(
            "GET",
            "/conversation/state/" + session_id
        )

    def close(self, session_id):

        return self.request(
            "POST",
            "/conversation/close",
            {"session_id": session_id}
        )