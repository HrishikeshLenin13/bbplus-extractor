"""Fifteen offline maintenance improvements for batch 01 (synthetic HTML/URLs only)."""
import json
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

from extract_bbplus import (
    clean_html,
    collect_media,
    discovered_links,
    extract_quiz,
    normalize,
)
from validate_jsonl import validate_jsonl

PASSAGE_STATUS_HTML = (
    '<div class="wpProQuiz_question"><div class="wpProQuiz_question_text">'
    '<div class="lsqb-passage-content">Passage body</div>Stem?</div>'
    '<ul class="wpProQuiz_questionList"><li class="wpProQuiz_questionListItem">'
    '<label>Choice<span class="ld-quiz-question-item__status">Correct answer</span></label>'
    "</li></ul></div>"
)
QUIZ_URL = "https://bbplus.plus/courses/test/quizzes/batch-01/"


class MaintenanceQualityBatch01(unittest.TestCase):
    def test_01_choice_status_labels_stripped(self):
        row = extract_quiz(PASSAGE_STATUS_HTML, QUIZ_URL)[0]
        self.assertEqual(row["choices"][0]["text"], "Choice")

    def test_02_passage_text_extracted(self):
        row = extract_quiz(PASSAGE_STATUS_HTML, QUIZ_URL)[0]
        self.assertEqual(row["passage_text"], "Passage body")

    def test_03_passage_html_extracted(self):
        row = extract_quiz(PASSAGE_STATUS_HTML, QUIZ_URL)[0]
        self.assertIn("lsqb-passage-content", row["passage_html"])

    def test_04_question_stem_excludes_passage(self):
        row = extract_quiz(PASSAGE_STATUS_HTML, QUIZ_URL)[0]
        self.assertEqual(row["question_text"], "Stem?")
        self.assertNotIn("Passage body", row["question_text"])

    def test_05_lazy_loaded_media_urls(self):
        html = (
            '<div class="wpProQuiz_question"><img data-lazy-src='
            '"/wp-content/uploads/2025/demo.png"/></div>'
        )
        box = BeautifulSoup(html, "html.parser").select_one(".wpProQuiz_question")
        urls = collect_media(box, QUIZ_URL)
        self.assertEqual(urls, ["https://bbplus.plus/wp-content/uploads/2025/demo.png"])

    def test_06_normalize_percent_decodes_paths(self):
        encoded = "https://bbplus.plus/courses/2025%20demo/"
        self.assertEqual(normalize(encoded), "https://bbplus.plus/courses/2025 demo/")

    def test_07_normalize_collapses_duplicate_slashes(self):
        self.assertEqual(
            normalize("https://bbplus.plus/courses//2025-demo/"),
            "https://bbplus.plus/courses/2025-demo/",
        )

    def test_08_normalize_rejects_blank_strings(self):
        for value in ("", "   ", "\t"):
            self.assertIsNone(normalize(value))

    def test_09_discovered_links_skip_javascript_hrefs(self):
        html = (
            f'<a href="{QUIZ_URL}">ok</a>'
            '<a href="javascript:void(0)">bad</a>'
        )
        quizzes, _ = discovered_links(html, "https://bbplus.plus/courses/test/")
        self.assertEqual(quizzes, {QUIZ_URL})

    def test_10_data_is_correct_one_marks_choice(self):
        html = (
            '<div class="wpProQuiz_question"><div class="wpProQuiz_question_text">'
            'Pick</div><ul><li class="wpProQuiz_questionListItem" data-is-correct="1">'
            "<label>A</label></li></ul></div>"
        )
        row = extract_quiz(html, QUIZ_URL)[0]
        self.assertEqual(row["correct_option_indexes"], [0])

    def test_11_clean_html_strips_inline_event_handlers(self):
        node = BeautifulSoup('<p onclick="alert(1)">Hi</p>', "html.parser").p
        self.assertNotIn("onclick", clean_html(node))

    def test_12_validate_jsonl_rejects_non_object_choices(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.jsonl"
            path.write_text(
                json.dumps({"id": "one", "choices": ["not-an-object"]}) + "\n",
                encoding="utf-8",
            )
            self.assertFalse(validate_jsonl(path)["ok"])

    def test_13_validate_jsonl_rejects_non_list_answers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.jsonl"
            path.write_text(
                json.dumps(
                    {"id": "one", "choices": [{"text": "A"}], "correct_option_indexes": 0}
                )
                + "\n",
                encoding="utf-8",
            )
            report = validate_jsonl(path)
            self.assertFalse(report["ok"])
            self.assertIn("list", report["errors"][0]["message"])

    def test_14_normalize_accepts_www_host(self):
        self.assertEqual(
            normalize("https://www.bbplus.plus/courses/demo/"),
            "https://www.bbplus.plus/courses/demo/",
        )

    def test_15_discovered_links_resolve_relative_quiz_paths(self):
        html = '<a href="/courses/2026-demo/lessons/x/quizzes/module-1/">rel</a>'
        quizzes, _ = discovered_links(html, "https://bbplus.plus/courses/2026-demo/")
        self.assertEqual(
            quizzes,
            {"https://bbplus.plus/courses/2026-demo/lessons/x/quizzes/module-1/"},
        )


if __name__ == "__main__":
    unittest.main()