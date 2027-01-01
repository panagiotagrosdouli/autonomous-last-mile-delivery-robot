import json
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest
from scripts.dashboard import serve
from scripts.dashboard_state import Telemetry


def test_read_only_http_and_freshness():
    now = [0.0]
    cache = Telemetry(clock=lambda: now[0])
    server = serve(cache, 0, b'<html>HERMES</html>')
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    root = f'http://127.0.0.1:{server.server_port}'
    try:
        assert urlopen(root, timeout=2).read() == b'<html>HERMES</html>'
        data = json.load(urlopen(root+'/api/telemetry', timeout=2))
        assert data['streams']['rgb']['status'] == 'unavailable'
        cache.update('rgb', frame=b'jpeg')
        assert urlopen(root+'/frame/rgb?123', timeout=2).read() == b'jpeg'
        now[0] = 3.0
        with pytest.raises(HTTPError) as error:
            urlopen(root+'/frame/rgb', timeout=2)
        assert error.value.code == 404
        with pytest.raises(HTTPError) as error:
            urlopen(Request(root+'/api/telemetry', method='POST'), timeout=2)
        assert error.value.code == 501
        with pytest.raises(HTTPError) as error:
            urlopen(Request(root, headers={'Host': 'external.example'}), timeout=2)
        assert error.value.code == 403
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
