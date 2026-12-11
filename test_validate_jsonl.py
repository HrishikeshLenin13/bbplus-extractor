import json,tempfile,unittest
from pathlib import Path
from validate_jsonl import validate_jsonl
class JsonlPreflight(unittest.TestCase):
    def test_bom_empty_lines_duplicates_and_invalid_answers(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'questions.jsonl';rows=[{'id':'one','choices':[{'text':'A'}],'correct_option_indexes':[0]},{'id':'two','correct_option_indexes':None}]
            path.write_text('\ufeff'+json.dumps(rows[0])+'\n\n'+json.dumps(rows[1])+'\n',encoding='utf-8');before=path.read_bytes();self.assertTrue(validate_jsonl(path)['ok']);self.assertEqual(path.read_bytes(),before)
            path.write_text(json.dumps(rows[0])+'\n'+json.dumps(rows[0])+'\n'+json.dumps({'id':'three','choices':[],'correct_option_indexes':[0]})+'\n{bad',encoding='utf-8');result=validate_jsonl(path);self.assertFalse(result['ok']);self.assertEqual([e['line'] for e in result['errors']],[2,3,4]);self.assertEqual(result['records'],4)


    def test_cap_keeps_counting_and_preserves_failure_exit(self):
        import contextlib
        import io
        from validate_jsonl import main

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'questions.jsonl'
            path.write_text('{}\n{"id":"ok"}\n{"id":"ok"}\n{bad\n', encoding='utf-8')
            report = validate_jsonl(path, max_errors=1)
            self.assertFalse(report['ok'])
            self.assertEqual(report['records'], 4)
            self.assertEqual(report['error_count'], 3)
            self.assertEqual([entry['line'] for entry in report['errors']], [1])
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main([str(path), '--max-errors', '0']), 1)
            self.assertEqual(json.loads(output.getvalue()), {
                'ok': False, 'records': 4, 'errors': [], 'error_count': 3,
            })
            with self.assertRaises(ValueError):
                validate_jsonl(path, max_errors=-1)


    def test_cli_validates_utf8_stdin_and_keeps_physical_line_numbers(self):
        import subprocess
        import sys

        cli = Path(__file__).with_name("validate_jsonl.py")
        result = subprocess.run(
            [sys.executable, str(cli), "-", "--max-errors", "1"],
            input='\ufeff{"id":"café"}\n\n{"id":"café"}\n'.encode("utf-8"),
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "ok": False, "records": 2, "error_count": 1,
            "errors": [{"line": 3, "message": "duplicate id"}],
        })
        bad_encoding = subprocess.run(
            [sys.executable, str(cli), "-"], input=b"\xff", capture_output=True, check=False,
        )
        self.assertEqual(bad_encoding.returncode, 1)
        self.assertFalse(json.loads(bad_encoding.stdout)["ok"])
        self.assertEqual(bad_encoding.stderr, b"")

    def test_rejects_duplicate_object_members_without_stopping_the_scan(self):
        from validate_jsonl import validate_stream

        report = validate_stream([
            '{"id":"original","id":"replacement"}',
            '{"id":"nested","choices":[{"text":"first","te\\u0078t":"second"}]}',
            '{"id":"replacement","choices":[{"text":"first"},{"text":"second"}]}',
        ], max_errors=1)

        self.assertEqual(report, {
            "ok": False,
            "records": 3,
            "error_count": 2,
            "errors": [{"line": 1, "message": "duplicate JSON object member: 'id'"}],
        })


    def test_deep_record_does_not_interrupt_the_scan(self):
        from unittest.mock import patch
        from validate_jsonl import validate_stream

        with patch('validate_jsonl.json.loads', side_effect=[
            {'id': 'ok'}, RecursionError('decoder limit'), {'id': 'ok'},
        ]) as loads:
            report = validate_stream(['{"id":"ok"}', 'nested record', '{"id":"ok"}'], max_errors=1)
        self.assertEqual(loads.call_count, 3)
        self.assertEqual(report, {
            'ok': False, 'records': 3, 'error_count': 2,
            'errors': [{'line': 2, 'message': 'JSON nesting exceeds the decoder limit'}],
        })
