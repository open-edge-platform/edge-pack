# tests/test_host.py — unit tests for edgepack_shared.host
#
# SPDX-License-Identifier: MIT

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from edgepack_shared.host import _parse_os_release_text


class TestParseOsReleaseText(unittest.TestCase):
    def test_standard_ubuntu_os_release(self):
        text = (
            'PRETTY_NAME="Ubuntu 24.04.1 LTS"\n'
            'NAME="Ubuntu"\n'
            'VERSION_ID="24.04"\n'
            'VERSION="24.04.1 LTS (Noble Numbat)"\n'
            'VERSION_CODENAME=noble\n'
            'ID=ubuntu\n'
            'ID_LIKE=debian\n'
        )
        result = _parse_os_release_text(text)
        self.assertEqual(result['PRETTY_NAME'], 'Ubuntu 24.04.1 LTS')
        self.assertEqual(result['NAME'], 'Ubuntu')
        self.assertEqual(result['VERSION_ID'], '24.04')
        self.assertEqual(result['VERSION'], '24.04.1 LTS (Noble Numbat)')
        self.assertEqual(result['VERSION_CODENAME'], 'noble')
        self.assertEqual(result['ID'], 'ubuntu')
        self.assertEqual(result['ID_LIKE'], 'debian')

    def test_single_quoted_values(self):
        text = (
            "NAME='Alpine Linux'\n"
            "PRETTY_NAME='My OS (v1.0) #not-a-comment'\n"
            "LITERAL='foo \\\"bar\\\" \\\\ \\$ \\`baz\\`'\n"
        )
        result = _parse_os_release_text(text)
        self.assertEqual(result['NAME'], 'Alpine Linux')
        self.assertEqual(result['PRETTY_NAME'], 'My OS (v1.0) #not-a-comment')
        # Single-quoted values must remain literal (no backslash unescaping).
        self.assertEqual(result['LITERAL'], 'foo \\"bar\\" \\\\ \\$ \\`baz\\`')

    def test_double_quoted_escaped_characters(self):
        text = (
            'QUOTED="Foo \\"Bar\\""\n'
            'BACKSLASH="C:\\\\path\\\\to\\\\dir"\n'
            'DOLLAR="price \\$100"\n'
            'BACKTICK="run \\`cmd\\`"\n'
            'OTHER_ESCAPE="keep \\n literal"\n'
        )
        result = _parse_os_release_text(text)
        self.assertEqual(result['QUOTED'], 'Foo "Bar"')
        self.assertEqual(result['BACKSLASH'], 'C:\\path\\to\\dir')
        self.assertEqual(result['DOLLAR'], 'price $100')
        self.assertEqual(result['BACKTICK'], 'run `cmd`')
        self.assertEqual(result['OTHER_ESCAPE'], 'keep \\n literal')

    def test_preserves_spaces_and_special_chars(self):
        text = (
            'SPACED="  leading and trailing  "\n'
            "SINGLE_SPACED='  keep  spaces  '\n"
            'EQUALS="a=b=c"\n'
            'SYMBOLS="OS/2; v4.5: (special!)"\n'
        )
        result = _parse_os_release_text(text)
        self.assertEqual(result['SPACED'], '  leading and trailing  ')
        self.assertEqual(result['SINGLE_SPACED'], '  keep  spaces  ')
        self.assertEqual(result['EQUALS'], 'a=b=c')
        self.assertEqual(result['SYMBOLS'], 'OS/2; v4.5: (special!)')

    def test_comments_blank_lines_and_malformed_entries(self):
        text = (
            '\n'
            '   \n'
            '# Full line comment\n'
            '  # Indented comment\n'
            'MALFORMED_LINE_WITHOUT_EQUALS\n'
            '=value_with_empty_key\n'
            '   =value_with_whitespace_key\n'
            'EMPTY_VALUE=\n'
            'EMPTY_DOUBLE=""\n'
            "EMPTY_SINGLE=''\n"
            'VALID_KEY=ok\n'
            'UNCLOSED_DOUBLE="hello\n'
            "UNCLOSED_SINGLE='world\n"
            'SINGLE_QUOTE_CHAR="\n'
        )
        result = _parse_os_release_text(text)
        self.assertEqual(
            result,
            {
                'EMPTY_VALUE': '',
                'EMPTY_DOUBLE': '',
                'EMPTY_SINGLE': '',
                'VALID_KEY': 'ok',
                'UNCLOSED_DOUBLE': '"hello',
                'UNCLOSED_SINGLE': "'world",
                'SINGLE_QUOTE_CHAR': '"',
            },
        )


if __name__ == '__main__':
    unittest.main()

