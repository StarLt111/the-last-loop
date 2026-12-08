# -*- coding: utf-8 -*-
"""Enable GitHub Pages for this repository (main /docs), idempotently."""
import json
import sys
import urllib.error
import urllib.request

sys.path.insert(0, r'D:\Program Files\Develope\知识表示\TheLastLoop\dev')
import release  # noqa: E402

API = 'https://api.github.com/repos/%s/pages' % release.REPO


def call(method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header('Authorization', 'token ' + release.token())
    req.add_header('Accept', 'application/vnd.github+json')
    req.add_header('User-Agent', 'lastloop-pages')
    if data:
        req.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode()
            return resp.status, (json.loads(body) if body.strip() else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


status, body = call('GET', API)
if status == 200:
    print('pages already on:', body.get('html_url'), body.get('status'))
else:
    status, body = call('POST', API, {'source': {'branch': 'main', 'path': '/docs'}})
    print('enable ->', status)
    print(json.dumps(body, indent=2)[:600] if not isinstance(body, dict) or status >= 300 else
          body.get('html_url'))
