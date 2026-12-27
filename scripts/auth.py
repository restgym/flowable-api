import base64
import json
import posixpath
from urllib.parse import unquote

from mitmproxy import http

# Flowable's REST API requires HTTP basic authentication. The proxy authenticates every request as the administrator
# that the Flowable REST app creates at startup (flowable.rest.app.admin.user-id and .password in
# flowable-default.properties), who has the privileges to access the REST API.
CREDENTIALS = base64.b64encode(b'rest-admin:test').decode()

# Requests that would end the session of the proxy, answered by the proxy with 471 and never forwarded to the API:
# changing the password of rest-admin (even to null) or deleting it, through the process API (in the specification) or
# the IDM API (reachable, not in the specification)
BLOCKED_PATHS = {
    '/flowable-rest/service/identity/users/rest-admin',
    '/flowable-rest/idm-api/users/rest-admin',
}
# Removing a privilege of rest-admin (IDM API): DELETE /flowable-rest/idm-api/privileges/<id>/users/rest-admin, where
# the id of the privilege is generated at startup
PRIVILEGES_PREFIX = '/flowable-rest/idm-api/privileges/'
PRIVILEGES_SUFFIX = '/users/rest-admin'


# The path as the API reads it (Tomcat): without the query and the parameters of the segments (;...), decoded once, with
# . and .. segments resolved, without repeated or trailing slashes
def normalize_path(path):
    path = path.split('?', 1)[0]
    path = '/'.join(segment.split(';', 1)[0] for segment in path.split('/'))
    path = posixpath.normpath('/' + unquote(path))
    return '/' + path.lstrip('/')


def is_blocked(method, path):
    method, path = method.upper(), normalize_path(path)
    if method in ('PUT', 'DELETE') and path in BLOCKED_PATHS:
        return True
    return (method == 'DELETE' and path.startswith(PRIVILEGES_PREFIX) and path.endswith(PRIVILEGES_SUFFIX)
            and '/' not in path[len(PRIVILEGES_PREFIX):-len(PRIVILEGES_SUFFIX)])


class Authenticate:

    def request(self, flow):
        if is_blocked(flow.request.method, flow.request.path):
            flow.response = http.HTTPResponse.make(
                471,
                json.dumps({'message': 'Blocked by RESTgym: the request would end the session of the proxy (user rest-admin)'}),
                {'Content-Type': 'application/json', 'X-RESTgym-Blocked': 'true'})
            flow.response.reason = 'Blocked by RESTgym'
            return
        flow.request.headers['Authorization'] = f'Basic {CREDENTIALS}'


addons = [Authenticate()]
