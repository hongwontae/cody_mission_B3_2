
import unittest
from unittest.mock import patch

from mission_code.main import (
    validate_output,
    parse_args,
    apply_safe_mode,
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
    DEFAULT_MAX_TOKENS,
    SAFE_MODE_MAX_LINES
)


class TestValidation(unittest.TestCase):

    # ==============================
    # 커밋 메시지 검증
    # ==============================

    def test_valid_commit(self):
        validate_output(
            "commit",
            "feat: 로그인 기능 추가"
        )

    def test_invalid_commit_type(self):
        with self.assertRaises(ValueError):
            validate_output(
                "commit",
                "unknown: 로그인 기능 추가"
            )

    def test_multiline_commit(self):
        with self.assertRaises(ValueError):
            validate_output(
                "commit",
                "feat: 로그인 기능 추가\n추가 설명"
            )

    def test_empty_commit(self):
        with self.assertRaises(ValueError):
            validate_output("commit", "")

    def test_commit_max_length(self):
        text = "feat: " + "a" * 66

        self.assertEqual(len(text), 72)

        validate_output("commit", text)

    def test_commit_length_exceeded(self):
        text = "feat: " + "a" * 67

        with self.assertRaises(ValueError):
            validate_output("commit", text)

    # ==============================
    # PR 출력 검증
    # ==============================

    def test_valid_pr(self):
        text = """
# 로그인 기능 추가

## Why
- 사용자 인증 기능이 필요합니다.

## What
- 로그인 기능을 추가했습니다.

## How to Test
- 로그인 기능을 확인합니다.
""".strip()

        validate_output("pr", text)

    def test_invalid_pr(self):
        text = """
# 로그인 기능 추가

## Why
- 사용자 인증 기능이 필요합니다.

## What
- 로그인 기능을 추가했습니다.
""".strip()

        with self.assertRaises(ValueError):
            validate_output("pr", text)

    def test_invalid_pr_title(self):
        text = """
로그인 기능 추가

## Why
- 사용자 인증 기능이 필요합니다.

## What
- 로그인 기능을 추가했습니다.

## How to Test
- 로그인 기능을 확인합니다.
""".strip()

        with self.assertRaises(ValueError):
            validate_output("pr", text)

    def test_pr_title_max_length(self):
        title = "a" * 80

        text = f"""
# {title}

## Why
- 변경 배경

## What
- 변경 사항

## How to Test
- 테스트 방법
""".strip()

        validate_output("pr", text)

    def test_pr_title_length_exceeded(self):
        title = "a" * 81

        text = f"""
# {title}

## Why
- 변경 배경

## What
- 변경 사항

## How to Test
- 테스트 방법
""".strip()

        with self.assertRaises(ValueError):
            validate_output("pr", text)

    def test_pr_missing_bullet(self):
        text = """
# 로그인 기능 추가

## Why
사용자 인증 기능이 필요합니다.

## What
- 로그인 기능을 추가했습니다.

## How to Test
- 로그인 기능을 확인합니다.
""".strip()

        with self.assertRaises(ValueError):
            validate_output("pr", text)

    def test_pr_invalid_section_order(self):
        text = """
# 로그인 기능 추가

## What
- 로그인 기능을 추가했습니다.

## Why
- 사용자 인증 기능이 필요합니다.

## How to Test
- 로그인 기능을 확인합니다.
""".strip()

        with self.assertRaises(ValueError):
            validate_output("pr", text)

    # ==============================
    # CLI 파라미터 검증
    # ==============================

    @patch("sys.argv", ["main.py", "commit"])
    def test_default_cli_options(self):
        args = parse_args()

        self.assertEqual(args.mode, "commit")
        self.assertEqual(args.base, "main")
        self.assertEqual(args.model, DEFAULT_MODEL)
        self.assertEqual(
            args.temperature,
            DEFAULT_TEMPERATURE
        )
        self.assertEqual(
            args.max_tokens,
            DEFAULT_MAX_TOKENS
        )
        self.assertFalse(args.safe_mode)

    @patch(
        "sys.argv",
        [
            "main.py",
            "pr",
            "--base", "develop",
            "--model", "gemini-test-model",
            "--temperature", "0.5",
            "--max-tokens", "4096",
            "--safe-mode"
        ]
    )
    def test_custom_cli_options(self):
        args = parse_args()

        self.assertEqual(args.mode, "pr")
        self.assertEqual(args.base, "develop")
        self.assertEqual(
            args.model,
            "gemini-test-model"
        )
        self.assertEqual(args.temperature, 0.5)
        self.assertEqual(args.max_tokens, 4096)
        self.assertTrue(args.safe_mode)

    @patch(
        "sys.argv",
        ["main.py", "commit", "--temperature", "3"]
    )
    def test_invalid_temperature(self):
        with self.assertRaises(SystemExit) as context:
            parse_args()

        self.assertEqual(context.exception.code, 2)

    @patch(
        "sys.argv",
        ["main.py", "commit", "--max-tokens", "-1"]
    )
    def test_invalid_max_tokens(self):
        with self.assertRaises(SystemExit) as context:
            parse_args()

        self.assertEqual(context.exception.code, 2)

    @patch("sys.argv", ["main.py", "hello"])
    def test_invalid_mode(self):
        with self.assertRaises(SystemExit) as context:
            parse_args()

        self.assertEqual(context.exception.code, 2)

    # ==============================
    # 안전 모드 검증
    # ==============================

    def test_safe_mode_large_diff(self):
        diff = "\n".join(
            f"line {i}"
            for i in range(500)
        )

        result = apply_safe_mode(diff)

        self.assertEqual(
            len(result.splitlines()),
            SAFE_MODE_MAX_LINES
        )

        self.assertEqual(
            result,
            "\n".join(
                diff.splitlines()[:SAFE_MODE_MAX_LINES]
            )
        )

    def test_safe_mode_small_diff(self):
        diff = "\n".join(
            f"line {i}"
            for i in range(50)
        )

        result = apply_safe_mode(diff)

        self.assertEqual(result, diff)


if __name__ == "__main__":
    unittest.main(verbosity=2)
