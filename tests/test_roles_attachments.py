import unittest
from email.message import EmailMessage

from mailweb.imap.bodystructure import parse_attachment_flags
from mailweb.mail.folders import order_folders
from mailweb.mail.models import Folder


class RolesAndAttachmentsTest(unittest.TestCase):
    def test_roles_order_folders_with_any_name(self):
        folders = [Folder("Archief", 0, 0), Folder("Prullenbak", 0, 0, "trash"),
                   Folder("Verzonden items", 0, 0, "sent"), Folder("INBOX", 0, 0)]
        self.assertEqual([f.name for f in order_folders(folders)], ["INBOX", "Verzonden items", "Prullenbak", "Archief"])

    def test_bodystructure_with_a_literal_filename(self):
        text = b'("text" "plain" ("charset" "utf-8") NIL NIL "7bit" 2 1 NIL NIL NIL NIL)'
        data = [(b'1 (UID 7 BODYSTRUCTURE (' + text + b'("application" "pdf" ("name" {5}', b"a.pdf"),
                b') NIL NIL "base64" 8 NIL ("attachment" NIL) NIL NIL) "mixed" NIL NIL NIL NIL))',
                b'2 (UID 8 BODYSTRUCTURE ' + text + b')']
        self.assertEqual(parse_attachment_flags(data), {7: True, 8: False})
        self.assertEqual(parse_attachment_flags([None]), {})
