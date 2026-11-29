# macOS 환경 설정 및 실행 가이드

## 1. 개발 환경

본 프로젝트는 Windows와 macOS 환경에서 모두 실행할 수 있다.

macOS에서 실행하기 위해 Python 소스 코드를 별도로 수정할 필요는 없으며, 운영체제에 맞게 가상환경과 환경변수를 설정하면 된다.

## 2. Python 및 Git 설치 확인

```bash
python3 --version
git --version
```

Python 3.10 이상의 버전이 필요하며, 프로젝트는 Python 3.12 환경을 기준으로 개발하였다.

## 3. 프로젝트 다운로드

```bash
git clone https://github.com/hongwontae/cody_mission_B3_2.git
cd cody_mission_B3_2
```

## 4. Python 가상환경 생성

프로젝트 루트 디렉터리에서 다음 명령어를 실행한다.

```bash
python3 -m venv .venv
```

기존 Windows 가상환경을 macOS로 옮긴 경우 그대로 사용하지 않고 새롭게 생성해야 한다.

### 가상환경 활성화

```bash
source .venv/bin/activate
```

### 가상환경 활성화 확인

```bash
python -c "import sys; print(sys.executable)"
```

출력된 경로가 `.venv/bin/python`을 가리키는지 확인한다.

### 가상환경 종료

```bash
deactivate
```

## 5. 라이브러리 설치

가상환경을 활성화한 상태에서 requests 라이브러리를 설치한다.

```bash
python -m pip install requests
```

## 6. API Key 환경변수 설정

Google AI Studio에서 Gemini API Key를 발급받는다.

https://aistudio.google.com/api-keys

터미널에서 다음 명령어를 실행한다.

```bash
export G_OPEN_API_KEY="YOUR_API_KEY"
```

### 환경변수 설정 확인

```bash
python -c "import os; print(bool(os.getenv('G_OPEN_API_KEY')))"
```

`True`가 출력되면 정상적으로 설정된 것이다.

export 명령어로 설정한 환경변수는 현재 터미널 세션과 해당 세션의 자식 프로세스에서 사용할 수 있다.

터미널을 종료하면 다시 설정해야 할 수 있다.

## 7. 프로그램 실행

모든 명령어는 프로젝트 루트 디렉터리에서 실행한다.

### 도움말

```bash
python mission_code/main.py --help
```

### 커밋 메시지 생성

```bash
git add mission_code/main.py
python mission_code/main.py commit
```

### PR 설명 생성

```bash
python mission_code/main.py pr --base main
```

### CLI 옵션 적용

```bash
python mission_code/main.py commit \
    --model gemini-3.1-flash-lite \
    --temperature 0.3 \
    --max-tokens 8192 \
    --safe-mode
```

## 8. 단위 테스트 실행

### 출력 형식 검증

```bash
python -m mission_code.test_validation
```

### 예외 처리 검증

```bash
python -m mission_code.test_exceptions
```

### 전체 테스트

```bash
python -m unittest mission_code.test_validation mission_code.test_exceptions -v
```

정상적으로 실행되면 37개의 단위 테스트가 통과해야 한다.

## 9. Windows와 macOS의 명령어 차이

| 구분 | Windows PowerShell | macOS |
|---|---|---|
| Python 버전 확인 | python --version | python3 --version |
| 가상환경 생성 | py -3.12 -m venv .venv | python3 -m venv .venv |
| 가상환경 활성화 | .\.venv\Scripts\Activate.ps1 | source .venv/bin/activate |
| 가상환경 종료 | deactivate | deactivate |
| 가상환경 삭제 | Remove-Item -Recurse -Force .venv | rm -rf .venv |
| 라이브러리 설치 | python -m pip install requests | 동일 |
| Python 경로 확인 | where.exe python | which python |
| 환경변수 설정 | $env:G_OPEN_API_KEY="KEY" | export G_OPEN_API_KEY="KEY" |
| 환경변수 삭제 | Remove-Item Env:G_OPEN_API_KEY | unset G_OPEN_API_KEY |
| 단위 테스트 실행 | python -m unittest | 동일 |

## 10. 문자 인코딩 호환성

Windows 환경에서 Git diff를 수집할 때 CP949와 UTF-8의 인코딩 차이로 인해 UnicodeDecodeError가 발생하였다.

이를 해결하기 위해 subprocess.run()에 다음 옵션을 적용하였다.

```python
encoding="utf-8",
errors="replace",
```

해당 옵션은 macOS 환경에서도 사용할 수 있으므로 별도로 제거하거나 수정할 필요가 없다.

## 11. 주의 사항

- Windows에서 생성한 가상환경을 macOS에서 그대로 사용하지 않는다.
- 운영체제마다 가상환경을 새롭게 생성한다.
- API Key는 환경변수로 관리한다.
- 가상환경과 API Key를 GitHub에 업로드하지 않는다.
- Git diff에 민감정보가 포함되어 있는지 확인한다.
- 안전 모드는 전송량 제한 기능이며 민감정보 마스킹 기능은 제공하지 않는다.

## 12. 결론

Python 표준 라이브러리와 requests를 사용하여 프로그램을 개발하였기 때문에 운영체제에 따른 소스 코드 변경을 최소화할 수 있었다.

Windows와 macOS의 환경 설정 방법은 다르지만, 프로그램 실행 방법과 Git 명령어, AI API 요청 방식은 동일하다.