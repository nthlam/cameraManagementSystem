import os
import json
from typing import Any, Optional

import requests


class MediaMTXError(Exception):
    def __init__(self, status_code: int, detail: str, data: Any = None):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail
        self.data = data


class MediaMTXClient:
    def __init__(self, base_url: Optional[str] = None, timeout_s: float = 5.0):
        self.base_url = (base_url or os.getenv('MEDIAMTX_API_URL') or 'http://localhost:9997/v3').rstrip('/')
        self.timeout_s = timeout_s

    def _log(self, direction: str, method: str, url: str, *, body: Any = None, status: int | None = None, resp: Any = None):
        print(f"\n--- MediaMTX {direction} ---")
        if direction == 'Request':
            print(f"{method} {url}")
            if body is not None:
                try:
                    print("Body:", json.dumps(body, ensure_ascii=False))
                except Exception:
                    print("Body:", body)
        else:
            print(f"Status: {status}")
            if resp is not None:
                try:
                    print("Body:", json.dumps(resp, ensure_ascii=False))
                except Exception:
                    print("Body:", resp)

    def _request(self, method: str, path: str, *, json_body: Any = None) -> Any:
        url = f"{self.base_url}{path}"
        self._log('Request', method, url, body=json_body)
        try:
            r = requests.request(method, url, json=json_body, timeout=self.timeout_s)
        except requests.RequestException as e:
            raise MediaMTXError(502, f"MediaMTX API unreachable: {e}")

        content_type = r.headers.get('content-type', '')
        data: Any
        if 'application/json' in content_type:
            try:
                data = r.json()
            except Exception:
                data = r.text
        else:
            data = r.text

        self._log('Response', method, url, status=r.status_code, resp=data)

        if r.status_code >= 400:
            detail = None
            if isinstance(data, dict):
                detail = data.get('error') or data.get('message')
            if not detail:
                detail = str(data)
            raise MediaMTXError(r.status_code, detail, data=data)

        return data

    def add_path(self, stream_path: str, source: str, *, source_on_demand: bool = True):
        body = {
            'source': source,
            'sourceOnDemand': bool(source_on_demand)
        }
        return self._request('POST', f"/config/paths/add/{stream_path}", json_body=body)

    def delete_path(self, stream_path: str):
        return self._request('DELETE', f"/config/paths/delete/{stream_path}")

    def get_path(self, stream_path: str):
        return self._request('GET', f"/paths/get/{stream_path}")

    def list_paths(self):
        return self._request('GET', '/paths/list')
