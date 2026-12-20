"""Security tests: credentials store, migration out of the app options, redaction, read-only mode and certificate
pinning (trust on first use). Run with: python3 -m unittest discover -s dhcp_reservations_beta/tests"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import ssl
import stat
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.join(HERE, "..")
PW = "s3cr3t-P@ss word/ü"  # characters that JSON and URL encoding change
USER = "ha-ipmanager"


def load_server(tmp):
    """A fresh copy of server.py whose files all live in tmp."""
    for k, name in (("OPTIONS_PATH", "options.json"), ("CREDS_PATH", "credentials.json"), ("CERT_PIN_PATH", "cert_pin.json"),
                    ("VERSIONS_DIR", "versions"), ("VIEWS_PATH", "views.json"), ("SETTINGS_PATH", "settings.json"),
                    ("KNOWN_PATH", "known.json"), ("RULES_PATH", "rules.json"), ("SCANS_PATH", "scans.json"),
                    ("VENDORS_PATH", "vendors.json"), ("FW_SETTINGS_PATH", "fw.json")):
        os.environ[k] = os.path.join(tmp, name)
    os.environ.pop("UNIFI_BASE", None)
    os.environ["HA_API"] = "http://127.0.0.1:9/none"  # Home Assistant is not reachable in the tests
    spec = importlib.util.spec_from_file_location("server_sec", os.path.join(ADDON, "app", "server.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)


class _QuietServer(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        pass  # the app drops connections to a console with the wrong certificate – expected here


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_json(path):
    return json.loads(read_text(path))


class Recorder:
    """A tiny HTTP(S) server: handler(method, path, body, headers) -> (status, json)."""

    def __init__(self, handler, certfile=None):
        rec = self
        self.calls = []

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _do(self):
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n) if n else b""
                body = json.loads(raw) if raw else None
                rec.calls.append((self.command, self.path, body, dict(self.headers)))
                st, out = handler(self.command, self.path, body, self.headers)
                data = json.dumps(out).encode()
                self.send_response(st)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            do_GET = do_POST = do_PUT = do_DELETE = _do

        self.srv = _QuietServer(("127.0.0.1", 0), H)
        if certfile:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.minimum_version = ssl.TLSVersion.TLSv1_2
            ctx.load_cert_chain(certfile)
            self.srv.socket = ctx.wrap_socket(self.srv.socket, server_side=True)
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


def unifi_mock(password=PW, write_status=200, echo_secret=False):
    """A UniFi OS console that knows one login."""
    def h(method, path, body, headers):
        if path == "/api/auth/login":
            ok = body and body.get("username") == USER and body.get("password") == password
            return (200, {"ok": True}) if ok else (401, {"error": "bad login"})
        if path.startswith("/proxy/network/api/self/sites"):
            return 200, {"meta": {"rc": "ok"}, "data": [{"name": "default", "desc": "Default"}]}
        if echo_secret:  # a controller that puts the password into its error text
            return 400, {"meta": {"rc": "error", "msg": f"invalid request password={password} ({password})"}}
        if method != "GET":
            return write_status, {"meta": {"rc": "error" if write_status >= 400 else "ok", "msg": "api.err.NoPermission"}, "data": []}
        if path.startswith("/proxy/network/v2/"):
            return 200, []
        return 200, {"meta": {"rc": "ok"}, "data": []}
    return h


@contextlib.contextmanager
def captured_log():
    buf = io.StringIO()
    with contextlib.redirect_stderr(buf):
        yield buf


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.s = load_server(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def opts(self, **kw):
        o = {"unifi_host": "127.0.0.1", "site": "default", "verify_ssl": False, "read_only": False}
        o.update(kw)
        write_json(self.s.OPTIONS_PATH, o)
        return o


# ---------------------------------------------------------------- storage
class CredentialStore(Base):
    def test_file_mode_0600_and_round_trip(self):
        self.s.save_creds(USER, PW)
        mode = stat.S_IMODE(os.stat(self.s.CREDS_PATH).st_mode)
        self.assertEqual(mode, 0o600)
        self.assertEqual(self.s.load_creds(), {"username": USER, "password": PW})
        self.assertFalse(os.path.exists(self.s.CREDS_PATH + ".tmp"))

    def test_mode_0600_even_with_open_umask(self):
        old = os.umask(0)
        try:
            self.s.save_creds(USER, PW)
            self.s.save_creds(USER, PW + "2")  # replacing keeps the mode
        finally:
            os.umask(old)
        self.assertEqual(stat.S_IMODE(os.stat(self.s.CREDS_PATH).st_mode), 0o600)

    def test_missing_or_broken_file(self):
        self.assertEqual(self.s.load_creds(), {"username": "", "password": ""})
        with open(self.s.CREDS_PATH, "w") as f:
            f.write("{broken")
        self.assertEqual(self.s.load_creds(), {"username": "", "password": ""})

    def test_backup_exclude(self):
        cfg = read_text(os.path.join(ADDON, "config.yaml"))
        self.assertRegex(cfg, r"(?m)^backup_exclude:\n(  - .+\n)*  - credentials\.json\n")
        # the Supervisor matches the patterns with PurePath.match against the file in the app's data folder
        host = pathlib.PurePath("/data/addons/data/abc123_dhcp_reservations_beta/credentials.json")
        self.assertTrue(host.match("credentials.json"))
        self.assertFalse(pathlib.PurePath("/data/addons/data/x/options.json").match("credentials.json"))

    def test_no_secret_in_option_defaults(self):
        cfg = read_text(os.path.join(ADDON, "config.yaml"))
        options = cfg.split("\noptions:\n", 1)[1].split("\nschema:\n", 1)[0]
        for key in ("username", "password", "api_key"):
            self.assertNotIn(f"  {key}:", options)
        schema = cfg.split("\nschema:\n", 1)[1]
        self.assertIn("  password: password?", schema)  # optional: an old configuration stays valid
        self.assertIn("  read_only: bool?", schema)


# ---------------------------------------------------------------- migration
class Migration(Base):
    def setUp(self):
        super().setUp()
        self.sup_status = 200
        self.sup = Recorder(lambda m, p, b, h: (self.sup_status, {"result": "ok"}))
        self.s.SUPERVISOR_API = f"http://127.0.0.1:{self.sup.port}"
        os.environ["SUPERVISOR_TOKEN"] = "sup-token-123"

    def tearDown(self):
        self.sup.close()
        os.environ.pop("SUPERVISOR_TOKEN", None)
        super().tearDown()

    def test_moves_secrets_and_cleans_options(self):
        self.opts(username=USER, password=PW, api_key="key-abcdef", daily_version=False)
        with captured_log() as logbuf:
            clean = self.s.migrate_login_options(self.s.load_options())
        self.assertEqual(self.s.load_creds(), {"username": USER, "password": PW})
        self.assertEqual(stat.S_IMODE(os.stat(self.s.CREDS_PATH).st_mode), 0o600)
        for k in ("username", "password", "api_key"):
            self.assertNotIn(k, clean)
        self.assertIs(clean["daily_version"], False)  # other options are kept
        # the Supervisor got the cleaned options
        (method, path, body, headers), = self.sup.calls
        self.assertEqual((method, path), ("POST", "/addons/self/options"))
        self.assertEqual(body, {"options": clean})
        self.assertEqual(headers.get("Authorization"), "Bearer sup-token-123")
        # the running instance does not keep them either
        on_disk = read_json(self.s.OPTIONS_PATH)
        self.assertNotIn("password", on_disk)
        self.assertNotIn("api_key", on_disk)
        out = logbuf.getvalue()
        self.assertIn("moved", out)
        self.assertNotIn(PW, out)
        self.assertNotIn("key-abcdef", out)

    def test_login_entered_in_the_options_replaces_the_stored_one(self):
        self.s.save_creds("older", "older-pw")
        self.opts(username=USER, password=PW)
        with captured_log():
            self.s.migrate_login_options(self.s.load_options())
        self.assertEqual(self.s.load_creds(), {"username": USER, "password": PW})
        self.assertEqual(len(self.sup.calls), 1)

    def test_username_alone_does_not_touch_the_login(self):
        self.s.save_creds("older", "older-pw")
        self.opts(username=USER)
        with captured_log():
            clean = self.s.migrate_login_options(self.s.load_options())
        self.assertEqual(self.s.load_creds(), {"username": "older", "password": "older-pw"})
        self.assertNotIn("username", clean)

    def test_nothing_to_do(self):
        o = self.opts()
        with captured_log():
            self.assertEqual(self.s.migrate_login_options(self.s.load_options()), o)
        self.assertEqual(self.sup.calls, [])
        self.assertFalse(os.path.exists(self.s.CREDS_PATH))

    def test_empty_old_keys_are_dropped_without_supervisor_call(self):
        self.opts(username="", password="", api_key="")
        with captured_log():
            clean = self.s.migrate_login_options(self.s.load_options())
        self.assertNotIn("username", clean)
        self.assertEqual(self.sup.calls, [])

    def test_supervisor_refuses(self):
        self.sup_status = 400
        self.opts(username=USER, password=PW)
        with captured_log() as logbuf:
            self.s.migrate_login_options(self.s.load_options())
        self.assertEqual(self.s.load_creds()["password"], PW)
        self.assertIn("clear them by hand", logbuf.getvalue())
        self.assertNotIn(PW, logbuf.getvalue())
        self.assertNotIn("password", read_json(self.s.OPTIONS_PATH))

    def test_api_key_alone_is_not_kept(self):
        self.opts(api_key="key-abcdef")
        with captured_log():
            self.s.migrate_login_options(self.s.load_options())
        self.assertEqual(self.s.load_creds(), {"username": "", "password": ""})
        self.assertNotIn("key-abcdef", read_text(self.s.OPTIONS_PATH))


# ---------------------------------------------------------------- redaction
class Redaction(Base):
    def test_registered_values_and_encodings(self):
        self.s.register_secret(PW)
        for text in (f"x {PW} y", json.dumps({"p": PW}), urllib.request.quote(PW, safe="")):
            self.assertNotIn(PW, self.s.redact(text))
            self.assertIn("***", self.s.redact(text))

    def test_key_value_patterns(self):
        for text, secret in (('password=hunter22', "hunter22"), ('{"password": "hunter22"}', "hunter22"),
                             ("X-API-KEY: abcdef123", "abcdef123"), ("token=eyJhbGciOi", "eyJhbGciOi"),
                             ("api_key='k-123456'", "k-123456"), ("Authorization: Bearer", "Bearer")):
            self.assertNotIn(secret, self.s.redact(text), text)
        self.assertEqual(self.s.redact("bypass=1 compass: north"), "bypass=1 compass: north")

    def test_log_never_prints_the_password(self):
        self.s.save_creds(USER, PW)
        with captured_log() as buf:
            self.s.log("Login with", PW, {"password": PW})
            self.s.log("debug", repr(self.s.load_creds()))
        self.assertNotIn(PW, buf.getvalue())
        self.assertIn("***", buf.getvalue())


# ---------------------------------------------------------------- HTTP: access endpoints, read-only mode, error answers
class Endpoints(Base):
    def setUp(self):
        super().setUp()
        self.mock_cfg = {}
        self.uni = Recorder(lambda *a: unifi_mock(**self.mock_cfg)(*a))
        self.opts(unifi_host=f"http://127.0.0.1:{self.uni.port}")
        self.app = self.s.BoundedServer(("127.0.0.1", 0), self.s.Handler)
        threading.Thread(target=self.app.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.app.server_address[1]}"
        self.s.API = self.s.Unifi(self.s.load_options())

    def tearDown(self):
        self.app.shutdown()
        self.app.server_close()
        self.uni.close()
        super().tearDown()

    def req(self, path, body=None, headers=None):
        data = json.dumps(body).encode() if body is not None else None
        r = urllib.request.Request(self.url + path, data=data, method="POST" if body is not None else "GET",
                                   headers={"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(r, timeout=10) as resp:
                raw = resp.read().decode()
                return resp.status, json.loads(raw), raw
        except urllib.error.HTTPError as e:
            raw = e.read().decode()
            return e.code, json.loads(raw), raw

    def test_setup_needed_without_login(self):
        with captured_log():
            st, body, _ = self.req("/api/snapshot")
        self.assertEqual(st, 503)
        self.assertTrue(body.get("setup"))
        st, body, _ = self.req("/api/access")
        self.assertEqual(body["password_set"], False)

    def test_save_login_never_returns_the_password(self):
        with captured_log() as logbuf:
            st, body, raw = self.req("/api/access", {"username": USER, "password": PW},
                                     {"X-Remote-User-Groups": "system-users,system-admin"})
            self.assertEqual(st, 200, raw)
            self.assertEqual(body["password_set"], True)
            self.assertEqual(body["username"], USER)
            st, _, raw2 = self.req("/api/access")
        for r in (raw, raw2, logbuf.getvalue()):
            self.assertNotIn(PW, r)
            self.assertNotIn(json.dumps(PW)[1:-1], r)
        self.assertEqual(self.s.load_creds(), {"username": USER, "password": PW})
        self.assertEqual(stat.S_IMODE(os.stat(self.s.CREDS_PATH).st_mode), 0o600)

    def test_wrong_login_is_not_saved(self):
        self.s.save_creds(USER, PW)
        self.s.API = self.s.Unifi(self.s.load_options())
        with captured_log() as logbuf:
            st, body, raw = self.req("/api/access", {"username": USER, "password": "wrong-pw-1"})
        self.assertEqual(st, 502)
        self.assertEqual(self.s.load_creds()["password"], PW)  # the old login stays
        self.assertEqual(self.s.API.password, PW)
        self.assertNotIn("wrong-pw-1", raw + logbuf.getvalue())

    def test_only_admins_change_the_login(self):
        with captured_log():
            st, body, _ = self.req("/api/access", {"username": USER, "password": PW}, {"X-Remote-User-Groups": "system-users"})
        self.assertEqual(st, 403)
        self.assertFalse(os.path.exists(self.s.CREDS_PATH))

    def test_username_only_keeps_the_password(self):
        self.s.save_creds("old-user", PW)
        self.s.API = self.s.Unifi(self.s.load_options())
        with captured_log():
            st, body, raw = self.req("/api/access", {"username": USER, "password": ""})
        self.assertEqual(st, 200, raw)
        self.assertEqual(self.s.load_creds(), {"username": USER, "password": PW})

    def test_read_only_refuses_writes_before_unifi(self):
        self.s.save_creds(USER, PW)
        self.opts(unifi_host=f"http://127.0.0.1:{self.uni.port}", read_only=True)
        self.s.API = self.s.Unifi(self.s.load_options())
        with captured_log():
            for path in ("/api/client", "/api/unreserve", "/api/pool", "/api/port_vlan", "/api/device_cmd", "/api/reconnect",
                         "/api/forget", "/api/fw_policy"):
                st, body, _ = self.req(path, {"mac": "aa:bb:cc:dd:ee:ff"})
                self.assertEqual(st, 403, path)
                self.assertTrue(body.get("read_only"), path)
            self.assertEqual(self.req("/api/access")[1]["read_only"], True)
        self.assertEqual([c for c in self.uni.calls if c[0] != "GET"], [], "a write reached UniFi")

    def test_reorder_endpoint_is_gone(self):
        with captured_log():
            st, _, _ = self.req("/api/fw_order", {"source_zone": "a", "destination_zone": "b", "order": []})
        self.assertEqual(st, 404)
        self.assertFalse(hasattr(self.s, "reorder_fw_policies"))

    def test_unifi_403_on_write_names_the_role(self):
        self.s.save_creds(USER, PW)
        self.s.API = self.s.Unifi(self.s.load_options())
        self.mock_cfg["write_status"] = 403
        with captured_log():
            with self.assertRaises(self.s.UnifiError) as cm:
                self.s.API.call("PUT", "/rest/user/1", {"name": "x"})
        self.assertEqual(cm.exception.status, 403)
        self.assertIn("Site Admin", cm.exception.hint)

    def test_error_answers_are_redacted(self):
        self.s.save_creds(USER, PW)
        self.s.API = self.s.Unifi(self.s.load_options())
        self.mock_cfg["echo_secret"] = True
        with captured_log() as logbuf:
            st, body, raw = self.req("/api/snapshot")
        self.assertGreaterEqual(st, 400)
        self.assertIn("***", raw)
        self.assertNotIn(PW, raw)
        self.assertNotIn(PW, logbuf.getvalue())

    def test_snapshot_and_version_contain_no_secret(self):
        self.s.save_creds(USER, PW)
        self.s.API = self.s.Unifi(self.s.load_options())
        with captured_log():
            st, body, raw = self.req("/api/snapshot")
            self.assertEqual(st, 200, raw)
            st, meta, _ = self.req("/api/versions", {"kind": "manual", "label": "t"})
            self.assertEqual(st, 200)
            _, _, ver = self.req(f"/api/versions/{meta['id']}")
        for text in (raw, ver):
            self.assertNotIn(PW, text)
            self.assertNotIn(USER, text)
        for root, _, files in os.walk(self.s.VERSIONS_DIR):
            for f in files:
                self.assertNotIn(PW, read_text(os.path.join(root, f)))
        self.assertFalse({"password", "username", "api_key"} & set(self.s.VERSION_FIELDS))


# ---------------------------------------------------------------- certificate pinning (trust on first use)
@unittest.skipUnless(shutil.which("openssl"), "openssl is needed to make test certificates")
class Tofu(Base):
    def setUp(self):
        super().setUp()
        self.certs = []
        for i in range(2):
            pem = os.path.join(self.tmp, f"c{i}.pem")
            subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", pem, "-out", pem + ".crt",
                            "-days", "2", "-subj", f"/CN=unifi-test-{i}"], check=True, capture_output=True)
            with open(pem + ".crt") as f:
                crt = f.read()
            with open(pem, "a") as f:
                f.write(crt)
            der = ssl.PEM_cert_to_DER_cert(crt)
            self.certs.append((pem, hashlib.sha256(der).hexdigest()))
        self.s.save_creds(USER, PW)
        self.srv = None

    def tearDown(self):
        if self.srv:
            self.srv.close()
        super().tearDown()

    def serve(self, i, port=0):
        if self.srv:
            self.srv.close()
        self.srv = Recorder(unifi_mock(), certfile=self.certs[i][0])
        return self.srv.port

    def api(self, port, **kw):
        self.opts(unifi_host=f"127.0.0.1:{port}", **kw)
        return self.s.Unifi(self.s.load_options())

    def test_first_use_pins_then_enforces(self):
        port = self.serve(0)
        api = self.api(port)
        with captured_log():
            api.call("GET", "/stat/sta")
        self.assertEqual(read_json(self.s.CERT_PIN_PATH)["sha256"], self.certs[0][1])
        # another certificate on the same address: refused, old and new fingerprint reported
        port = self.serve(1)
        api = self.api(port)  # a restart keeps the pin from the file
        with captured_log():
            with self.assertRaises(self.s.UnifiError) as cm:
                api.call("GET", "/stat/sta")
        self.assertIn("changed", str(cm.exception))
        cert = cm.exception.extra["cert"]
        self.assertEqual(cert["old"], self.s._fmt_fp(self.certs[0][1]))
        self.assertEqual(cert["new"], self.s._fmt_fp(self.certs[1][1]))
        self.assertEqual(read_json(self.s.CERT_PIN_PATH)["sha256"], self.certs[0][1], "the pin changed without a confirmation")
        self.assertEqual(self.srv.calls, [], "a request was sent over the untrusted connection")

    def test_change_only_after_confirmation(self):
        self.serve(0)
        api = self.api(self.srv.port)
        with captured_log():
            api.call("GET", "/stat/sta")
            port = self.serve(1)
            api = self.api(port)
            with self.assertRaises(self.s.UnifiError):
                api.call("GET", "/stat/sta")
            with self.assertRaises(self.s.UnifiError):  # a fingerprint the controller did not present is refused
                api.trust_new_cert(self.certs[0][1])
            api.trust_new_cert(self.certs[1][1])
            api.call("GET", "/stat/sta")
        self.assertEqual(read_json(self.s.CERT_PIN_PATH)["sha256"], self.certs[1][1])

    def test_configured_fingerprint_wins(self):
        port = self.serve(1)
        api = self.api(port, certificate_fingerprint=self.s._fmt_fp(self.certs[0][1]))
        with captured_log():
            with self.assertRaises(self.s.UnifiError) as cm:
                api.call("GET", "/stat/sta")
            self.assertIn("pinned fingerprint", str(cm.exception))
            with self.assertRaises(self.s.UnifiError):
                api.trust_new_cert(self.certs[1][1])
        self.assertFalse(os.path.exists(self.s.CERT_PIN_PATH))

    def test_password_is_sent_only_after_the_pin_check(self):
        port = self.serve(0)
        with captured_log():
            self.api(port).call("GET", "/stat/sta")
            port = self.serve(1)
            with self.assertRaises(self.s.UnifiError):
                self.api(port).call("GET", "/stat/sta")
        self.assertFalse(any(PW in json.dumps(c[2]) for c in self.srv.calls), "the login went to an unpinned console")


if __name__ == "__main__":
    unittest.main()
