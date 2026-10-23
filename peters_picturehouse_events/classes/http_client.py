import requests
from requests.adapters import HTTPAdapter
from requests.auth import HTTPBasicAuth
from urllib3.util.retry import Retry


class HttpClient:
    def __init__(self):
        self.session = requests.Session()

        retry = Retry(
            total=5,
            connect=5,
            read=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "HEAD", "OPTIONS"],
            respect_retry_after_header=True,
        )

        adapter = HTTPAdapter(max_retries=retry)

        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def get(
        self,
        url: str,
        params: dict | None = None,
        username: str | None = None,
        application_key: str | None = None,
        timeout: int = 30,
    ) -> requests.Response:
        """Perform a GET request with retries and optional HTTP Basic Auth."""

        auth = HTTPBasicAuth(username, application_key) if username and application_key else None

        return self.session.get(
            url,
            params=params,
            auth=auth,
            timeout=timeout,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; Python requests)",
                "Accept": "application/json",
            },
        )
