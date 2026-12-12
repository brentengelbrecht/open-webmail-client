"""A rejected password is sent once, and the server's login block is explained (real server)."""
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import fake_repo
from harness import start_server
from mailweb.errors import LoginBlocked, LoginRejected
from mailweb.imap import ImapEndpoint, ImapGateway
from mailweb.imap.connection import ImapConnection


class LoginBlockTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        proc, self.port = start_server(Path(tmp.name), fake_repo.build(Path(tmp.name)))
        self.addCleanup(proc.wait, 5)
        self.addCleanup(proc.terminate)

    def gateway(self, password):
        gateway = ImapGateway(ImapEndpoint("127.0.0.1", self.port, "me", password, timeout=10), 3)
        self.addCleanup(gateway.close)
        return gateway

    def attempt(self, gateway):
        try:
            gateway.run(lambda imap: imap.list_folders())
        except (LoginRejected, LoginBlocked) as exc:
            return type(exc)

    def test_rejected_password_is_sent_once_until_the_user_retries(self):
        gateway = self.gateway("wrong")
        original = ImapConnection._open
        with mock.patch.object(ImapConnection, "_open", autospec=True, side_effect=original) as opened:
            threads = [threading.Thread(target=self.attempt, args=(gateway,)) for _ in range(6)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            self.assertEqual((opened.call_count, self.attempt(gateway)), (1, LoginRejected))
            gateway.RETRY_GUARD_SECONDS = 0
            gateway.retry_login()
            self.assertEqual((self.attempt(gateway), opened.call_count), (LoginRejected, 2))

    def test_server_block_is_reported_as_such(self):
        results = [self.attempt(self.gateway("wrong")) for _ in range(6)]
        self.assertEqual(results[-1], LoginBlocked)
        self.assertEqual(self.attempt(self.gateway("secret")), LoginBlocked)
