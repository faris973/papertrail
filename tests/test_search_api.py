import sqlite3
import tempfile
import unittest
from pathlib import Path

import app
import papertrail_search
from fixtures import make_pdf


class ReadOnlySearchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        previous = app.DATA
        self.addCleanup(setattr, app, 'DATA', previous)
        app.DATA = Path(tmp.name) / 'Library #1'
        self.index = app.DATA / 'index.sqlite'

    def test_missing_index_is_never_created(self):
        app.DATA.mkdir()
        with self.assertRaises(sqlite3.OperationalError):
            papertrail_search.search(self.index, 'receipt')
        self.assertFalse(self.index.exists())

    def test_pdf_text_search_matches_ui_without_control_characters(self):
        path = app.DATA.parent / 'Sample.pdf'
        make_pdf(path)
        app.index_file(path)
        rows = papertrail_search.search(self.index, 'where is my warr')
        self.assertEqual(rows[0]['matching_pages'], app.search('warr', 'text')[0]['matching_pages'])
        self.assertEqual(rows[0]['page_count'], 3)
        self.assertNotIn(chr(1), rows[0]['snippet'])
        self.assertNotIn(chr(2), rows[0]['snippet'])
        self.assertEqual(papertrail_search.search(self.index, '*'), [])
