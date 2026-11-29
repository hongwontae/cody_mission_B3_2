# AI GitGen

Git diff를 기반으로 AI가 커밋 메시지와 Pull Request 설명을 자동으로 생성하는 Python CLI 프로그램입니다.

## 1. 프로젝트 소개

개발자가 코드 변경 사항을 직접 분석하고 설명을 작성해야 하는 번거로움을 줄이기 위해 개발했습니다.

Google Gemini API를 활용하여 Git 변경 사항을 분석하고, 프롬프트 엔지니어링을 통해 일관된 형식의 결과물을 생성합니다.

## 2. 주요 기능

- Git status 및 Git diff 수집
- Conventional Commits 형식의 커밋 메시지 생성
- Markdown 형식의 PR 제목 및 본문 생성
- argparse 기반 CLI 명령어 처리
- 환경변수를 활용한 API Key 관리
- CLI를 통한 AI 모델 및 요청 파라미터 변경
- AI 응답 길이 및 출력 형식 검증
- 안전 모드를 통한 Git diff 전송량 제한
- HTTP 오류 및 Git 명령 실행 오류 처리
- 입력·출력 토큰 사용량 및 API 호출 횟수 확인

## 3. 기술 스택

- Python 3.12
- Git
- Google Gemini REST API
- Gemini 3.1 Flash-Lite
- requests
- subprocess
- argparse
- unittest
- unittest.mock

## 4. 설치 방법

### 프로젝트 다운로드

```bash
git clone https://github.com/hongwontae/cody_mission_B3_2.git
cd cody_mission_B3_2
```

### Windows (PowerShell)

가상환경 생성 및 활성화:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### macOS / Linux

가상환경 생성 및 활성화:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 라이브러리 설치

```bash
python -m pip install requests
```

### 가상환경 종료

```bash
deactivate
```

## 5. API Key 설정

Google AI Studio에서 Gemini API Key를 발급받습니다.

https://aistudio.google.com/api-keys

발급받은 API Key를 환경변수로 설정합니다.

### Windows (PowerShell)

```powershell
$env:G_OPEN_API_KEY="YOUR_API_KEY"
```

### macOS / Linux

```bash
export G_OPEN_API_KEY="YOUR_API_KEY"
```

### 환경변수 설정 확인

```bash
python -c "import os; print(bool(os.getenv('G_OPEN_API_KEY')))"
```

`True`가 출력되면 환경변수가 정상적으로 설정된 상태입니다.

API Key는 소스 코드에 직접 작성하거나 GitHub에 업로드하지 않습니다.

## 6. 사용 방법

모든 명령어는 프로젝트 루트 디렉터리에서 실행합니다.

### 커밋 메시지 생성

```bash
git add <파일명>
python mission_code/main.py commit
```

프로그램은 `git diff --cached`를 실행하여 스테이징된 변경 사항을 분석합니다.

실제 출력 예시:

```text
--- Commit Message ---
feat: AI 모델 설정 옵션 추가 및 안전 모드 도입
----------------------
```

### PR 제목 및 본문 생성

```bash
python mission_code/main.py pr
```

프로그램은 `git diff main...HEAD`를 실행하여 공통 조상과 현재 HEAD 사이의 변경 사항을 분석합니다.

PR 모드를 사용하려면 대상 브랜치와 비교할 커밋된 변경 사항이 존재해야 합니다.

대상 브랜치를 변경할 수도 있습니다.

```bash
python mission_code/main.py pr --base develop
```

실제 출력 예시:

```text
--- PR Title ---
가상 환경 설정 가이드 추가 및 테스트 변수 선언

--- PR Body ---

## Why
- 가상환경 실행 및 종료 방법에 대한 안내가 필요합니다.

## What
- 가상환경 설정 가이드 파일 추가
- 테스트용 임시 변수 선언

## How to Test
- 테스트 수행 여부를 확인할 수 없습니다.
----------------------
```

### 도움말

```bash
python mission_code/main.py --help
```

## 7. CLI 옵션

| 옵션 | 설명 | 기본값 |
|---|---|---|
| commit | 커밋 메시지 생성 | - |
| pr | PR 제목 및 본문 생성 | - |
| --base | PR 대상 브랜치 | main |
| --model | 사용할 AI 모델 | gemini-3.1-flash-lite |
| --temperature | AI 응답의 무작위성 | 0.2 |
| --max-tokens | 최대 출력 토큰 수 | 8192 |
| --safe-mode | Git diff 전송량 제한 | 비활성화 |
| --help | 도움말 출력 | - |

### AI 파라미터 변경 예시

```bash
python mission_code/main.py commit --model gemini-3.1-flash-lite
```

```bash
python mission_code/main.py commit --temperature 0.3
```

```bash
python mission_code/main.py pr --max-tokens 4096
```

여러 옵션을 동시에 사용할 수도 있습니다.

```bash
python mission_code/main.py commit --temperature 0.3 --max-tokens 8192 --safe-mode
```

Temperature는 0.0부터 2.0까지 설정할 수 있으며, max-tokens는 양수로 설정해야 합니다. 모델에 따라 지원하는 최대 출력 토큰 수가 다를 수 있습니다.

## 8. 출력 형식 검증

AI가 생성한 결과물을 그대로 출력하지 않고 정해진 규칙에 맞는지 검증합니다.

### 커밋 메시지

- Conventional Commits 형식 사용
- 제목 한 줄 출력
- 권장 길이 50자
- 최대 길이 72자

### PR 제목 및 본문

- PR 제목 한 줄 출력
- 제목 최대 길이 80자
- Why, What, How to Test 섹션 필수
- 각 섹션에 최소 한 개 이상의 불릿 포함

출력 규칙을 위반한 경우 오류 메시지를 출력하고 종료합니다.

## 9. 안전 모드

외부 AI API로 전송되는 Git diff의 크기를 제한하기 위해 안전 모드를 구현했습니다.

```bash
python mission_code/main.py commit --safe-mode
```

안전 모드 활성화 시 Git diff의 처음 200줄까지만 AI API에 전달합니다.

실제 테스트 결과:

| 구분 | Git diff 줄 수 |
|---|---:|
| 원본 | 583 |
| 안전 모드 적용 | 200 |

안전 모드 적용 여부와 관계없이 최종 diff의 최대 길이는 30,000자로 제한됩니다.

안전 모드는 전송량을 제한하는 기능이며, API Key나 개인정보를 자동으로 마스킹하지 않습니다. 또한 일부 변경 사항이 분석에서 제외될 수 있으므로 사용자가 결과를 검토해야 합니다.

## 10. 프로그램 동작 과정

1. argparse를 통해 명령줄 인자를 분석합니다.
2. 환경변수에서 API Key를 가져옵니다.
3. subprocess를 통해 Git status와 Git diff를 수집합니다.
4. 변경 사항이 존재하는지 확인합니다.
5. 안전 모드 및 입력 크기 제한을 적용합니다.
6. 실행 모드에 맞는 프롬프트를 구성합니다.
7. CLI 옵션을 반영하여 Gemini API를 호출합니다.
8. JSON 응답에서 생성된 텍스트를 추출합니다.
9. 출력 길이와 형식을 검증합니다.
10. 생성 결과와 토큰 사용량을 터미널에 출력합니다.

## 11. 프롬프트 엔지니어링

다음 세 가지 프롬프트를 비교하는 실험을 진행했습니다.

- Prompt A: 단순 작업 지시
- Prompt B: 역할 및 제약 조건 지정
- Prompt C: 구체적인 규칙 및 Few-shot 예시 제공

### 실험 결과

| 구분 | 입력 토큰 | 출력 토큰 | 전체 토큰 |
|---|---:|---:|---:|
| Prompt A | 69 | 67 | 136 |
| Prompt B | 156 | 9 | 165 |
| Prompt C | 345 | 7 | 352 |

구체적인 규칙과 예시를 제공했을 때 출력 형식 및 커밋 유형 판단이 개선되는 것을 관찰했습니다.

다만 프롬프트별 1회씩 진행한 실험이므로 모든 상황에서 동일한 결과가 발생한다고 단정할 수는 없습니다.

자세한 내용은 [프롬프트 비교 실험 보고서](docs/prompt-experiment.md)를 참고하세요.

## 12. 예외 처리

다음과 같은 상황에 대한 예외 처리를 구현했습니다.

- API Key 미설정
- 잘못된 CLI 명령어 및 파라미터
- Git 미설치
- Git 명령 실행 실패
- Git 명령 실행 시간 초과
- 분석할 변경 사항 없음
- 지나치게 큰 Git diff
- HTTP 400 요청 오류
- HTTP 401 인증 오류
- HTTP 403 권한 오류
- HTTP 429 사용 한도 초과
- HTTP 500번대 서버 오류
- 네트워크 연결 및 응답 시간 초과
- AI 응답 데이터 및 출력 형식 오류

## 13. 테스트

Python 표준 라이브러리인 unittest와 unittest.mock을 사용하여 단위 테스트를 작성했습니다.

### 출력 형식 및 CLI 옵션 검증

```bash
python -m mission_code.test_validation
```

### 예외 처리 검증

```bash
python -m mission_code.test_exceptions
```

### 전체 단위 테스트 실행

```bash
python -m unittest mission_code.test_validation mission_code.test_exceptions -v
```

### 테스트 결과

| 테스트 구분 | 전체 | 성공 | 실패 |
|---|---:|---:|---:|
| Validation | 20 | 20 | 0 |
| Exception | 17 | 17 | 0 |
| 합계 | 37 | 37 | 0 |

37개의 단위 테스트가 모두 정상적으로 통과했습니다.

단위 테스트와 별도로 실제 Gemini API를 호출하여 커밋 메시지 및 PR 초안 생성 기능도 검증했습니다.

### 실제 API 테스트 결과

| 실행 모드 | 입력 토큰 | 출력 토큰 | 전체 토큰 | API 호출 횟수 |
|---|---:|---:|---:|---:|
| commit | 2016 | 13 | 2029 | 1 |
| pr | 687 | 127 | 814 | 1 |

## 14. 한계 및 주의 사항

- Git diff만으로 개발자의 모든 변경 의도를 파악할 수 없습니다.
- AI가 생성한 결과는 개발자의 검토가 필요합니다.
- 프로그램은 실제 커밋이나 PR을 자동으로 생성하지 않습니다.
- 외부 API로 Git diff를 전송하므로 민감정보가 포함되어 있는지 실행 전에 확인해야 합니다.
- 안전 모드는 민감정보 마스킹이 아닌 전송량 제한 기능입니다.
- 정상적인 생성 과정에서 API는 1회 호출됩니다.
- 토큰 사용량은 입력 크기와 AI 응답에 따라 달라집니다.
- 무료 API 사용 한도 및 모델 제공 정책에 따라 이용이 제한될 수 있습니다.

## 15. 관련 문서

- [프롬프트 비교 실험](docs/final_api_test.md)
- [트러블슈팅 보고서](docs/troubleshooting.md)
- [테스트 결과](docs/test-results.md)