
import os
import io
import unittest
import subprocess
import requests

from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch, Mock

from mission_code.main import main, MAX_DIFF_LENGTH


class TestExceptions(unittest.TestCase):

    def setUp(self):
        # 테스트용 API Key 설정
        self.env_patcher = patch.dict(
            os.environ,
            {"G_OPEN_API_KEY": "test-api-key"}
        )

        self.env_patcher.start()
        self.addCleanup(self.env_patcher.stop)

        # CLI 실행 인자 설정
        self.argv_patcher = patch(
            "sys.argv",
            ["main.py", "commit"]
        )

        self.argv_patcher.start()
        self.addCleanup(self.argv_patcher.stop)

        # Git status 결과 가상 설정
        self.status_patcher = patch(
            "mission_code.main.get_git_status",
            return_value="M  main.py"
        )

        self.mock_status = self.status_patcher.start()

        self.addCleanup(self.status_patcher.stop)

        # Git diff 결과 가상 설정
        self.diff_patcher = patch(
            "mission_code.main.get_git_diff",
            return_value="+print('hello')"
        )

        self.mock_diff = self.diff_patcher.start()

        self.addCleanup(self.diff_patcher.stop)

        # API 요청 차단 및 정상 응답 가상 설정
        self.api_patcher = patch(
            "mission_code.main.call_ai",
            return_value=(
                "feat: 테스트 기능 추가",
                {
                    "promptTokenCount": 100,
                    "candidatesTokenCount": 20,
                    "totalTokenCount": 120
                }
            )
        )

        self.mock_api = self.api_patcher.start()

        self.addCleanup(self.api_patcher.stop)

    def run_main(self):
        stdout = io.StringIO()
        stderr = io.StringIO()

        with redirect_stdout(stdout):
            with redirect_stderr(stderr):
                result = main()

        return (
            result,
            stdout.getvalue(),
            stderr.getvalue()
        )

    # ==============================
    # 정상 실행 검증
    # ==============================

    def test_successful_execution(self):
        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 0)

        self.assertIn(
            "feat: 테스트 기능 추가",
            stdout
        )

        self.mock_api.assert_called_once()

    # ==============================
    # 환경변수 오류
    # ==============================

    def test_missing_api_key(self):
        with patch.dict(
            os.environ,
            {},
            clear=True
        ):
            result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "API Key가 설정되지 않았습니다.",
            stderr
        )

        self.mock_api.assert_not_called()

    # ==============================
    # Git 관련 오류
    # ==============================

    def test_git_not_installed(self):
        self.mock_status.side_effect = (
            FileNotFoundError()
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "Git이 설치되어 있지 않습니다.",
            stderr
        )

        self.mock_api.assert_not_called()

    def test_git_timeout(self):
        self.mock_diff.side_effect = (
            subprocess.TimeoutExpired(
                cmd=["git", "diff"],
                timeout=10
            )
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "Git 명령 실행 시간 초과",
            stderr
        )

        self.mock_api.assert_not_called()

    def test_git_command_failure(self):
        self.mock_diff.side_effect = (
            subprocess.CalledProcessError(
                returncode=128,
                cmd=["git", "diff"],
                stderr="fatal: not a git repository"
            )
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "Git 명령 실행 실패",
            stderr
        )

        self.mock_api.assert_not_called()

    def test_empty_diff(self):
        self.mock_diff.return_value = ""

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 0)

        self.assertIn(
            "분석할 변경 사항이 없습니다.",
            stdout
        )

        self.mock_api.assert_not_called()

    def test_diff_too_large(self):
        self.mock_diff.return_value = (
            "a" * (MAX_DIFF_LENGTH + 1)
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "Git diff가 너무 큽니다.",
            stderr
        )

        self.mock_api.assert_not_called()

    # ==============================
    # API 네트워크 오류
    # ==============================

    def test_api_timeout(self):
        self.mock_api.side_effect = (
            requests.exceptions.Timeout()
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "API 응답 시간 초과",
            stderr
        )

        self.mock_api.assert_called_once()

    def test_connection_error(self):
        self.mock_api.side_effect = (
            requests.exceptions.ConnectionError(
                "Network connection failed"
            )
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "API 요청 실패",
            stderr
        )

        self.mock_api.assert_called_once()

    # ==============================
    # HTTP 상태 코드 오류
    # ==============================

    def create_http_error(self, status_code):
        response = Mock()

        response.status_code = status_code
        response.text = "Test HTTP Error"

        return requests.exceptions.HTTPError(
            response=response
        )

    def test_http_401(self):
        self.mock_api.side_effect = (
            self.create_http_error(401)
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "API 인증 또는 권한 오류",
            stderr
        )

    def test_http_403(self):
        self.mock_api.side_effect = (
            self.create_http_error(403)
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "API 인증 또는 권한 오류",
            stderr
        )

    def test_http_429(self):
        self.mock_api.side_effect = (
            self.create_http_error(429)
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "API 사용 한도 초과",
            stderr
        )

    def test_http_500(self):
        self.mock_api.side_effect = (
            self.create_http_error(500)
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "API 서버 내부 오류",
            stderr
        )

    def test_http_400(self):
        self.mock_api.side_effect = (
            self.create_http_error(400)
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "HTTP 오류: 400",
            stderr
        )

    # ==============================
    # AI 응답 검증 오류
    # ==============================

    def test_invalid_ai_response(self):
        self.mock_api.return_value = (
            "잘못된 커밋 메시지",
            {}
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "처리 오류",
            stderr
        )

    def test_invalid_response_structure(self):
        self.mock_api.side_effect = (
            KeyError("candidates")
        )

        result, stdout, stderr = self.run_main()

        self.assertEqual(result, 1)

        self.assertIn(
            "처리 오류",
            stderr
        )

    # ==============================
    # CLI 옵션 전달 검증
    # ==============================

    def test_api_parameter_delivery(self):
        with patch(
            "sys.argv",
            [
                "main.py",
                "commit",
                "--model", "gemini-test-model",
                "--temperature", "0.5",
                "--max-tokens", "4096"
            ]
        ):
            result, stdout, stderr = self.run_main()

        self.assertEqual(result, 0)

        self.mock_api.assert_called_once()

        kwargs = self.mock_api.call_args.kwargs

        self.assertEqual(
            kwargs["model"],
            "gemini-test-model"
        )

        self.assertEqual(
            kwargs["temperature"],
            0.5
        )

        self.assertEqual(
            kwargs["max_tokens"],
            4096
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
