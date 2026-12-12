import json
import socket
import threading
import unittest

from mailweb.accounts.models import Account
from mailweb.errors import BadRequest
from mailweb.imap.connection import quote
from mailweb.mail.search import build_criteria
from mailweb.web.http import json_response
from mailweb.web.server import WebServer
from mailweb.web.sessions import LoginThrottle


class HardeningTest(unittest.TestCase):
    def test_saved_password_does_not_follow_a_new_destination(self):
        old = Account("1", "n", "mail.example", 993, "u", "secret", True, True)
        for change in ({"host": "other"}, {"port": 1}, {"user": "v"}, {"tls": False}, {"tls_verify": False}):
            with self.assertRaises(BadRequest):
                old.updated(change)
            self.assertEqual(old.updated({**change, "password": "p"}).password, "p")
        self.assertEqual(old.updated({"name": "x", "host": "mail.example", "port": "993"}).password, "secret")

    def test_control_characters_are_refused(self):
        for query in ('from:"a\r\nX LOGOUT"', '"a\nb"', "a\x00b"):
            with self.assertRaises(BadRequest):
                build_criteria(query)
        with self.assertRaises(BadRequest):
            quote("a\r\nb")
        self.assertTrue(build_criteria("two\nwords"))          # unquoted line breaks are just whitespace

    def test_bad_lengths_are_answered_and_the_connection_closed(self):
        class App:
            def handle(self, request):
                return json_response({})

        server = WebServer(App(), "127.0.0.1", 0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        for header, status in (("Content-Length: -1", 400), ("Content-Length: abc", 400),
                               ("Transfer-Encoding: chunked", 400), ("Content-Length: 99999999", 413)):
            with socket.create_connection(server.httpd.server_address, timeout=3) as sock:
                sock.sendall(f"POST /api/login HTTP/1.1\r\nHost: x\r\n{header}\r\n\r\n".encode())
                reply = b"".join(iter(lambda: sock.recv(4096), b""))       # ends only if the server closes
            self.assertIn(f" {status} ".encode(), reply.split(b"\r\n")[0])

    def test_login_throttle(self):
        now = [0.0]
        throttle = LoginThrottle(limit=2, window=60, clock=lambda: now[0])
        self.assertEqual([throttle.acquire("a") for _ in range(3)], [True, True, False])
        self.assertTrue(throttle.acquire("b"))
        now[0] = 61
        self.assertTrue(throttle.acquire("a"))
