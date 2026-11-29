# 트러블슈팅 보고서

## 1. Python 가상환경 활성화 실패

### 문제 상황
Windows PowerShell에서 가상환경을 활성화하려고 했으나 `Activate.ps1` 파일을 찾을 수 없다는 오류가 발생하였다.

### 원인
일반 Windows Python이 아닌 MSYS2 Python으로 가상환경을 생성하여 `Scripts` 대신 `bin` 디렉터리가 생성되었다.

### 해결 방법
기존 가상환경을 삭제하고 Windows Python 3.12를 사용하여 다시 생성하였다.

```powershell
Remove-Item -Recurse -Force .venv
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

---

## 2. Python과 pip 실행 환경 불일치

### 문제 상황
`python`과 `pip` 명령어가 서로 다른 Python 환경을 사용하고 있었다.

### 원인
PATH 환경변수에서 MSYS2 Python의 경로가 일반 Windows Python보다 우선적으로 등록되어 있었다.

### 해결 방법
가상환경을 활성화하고 `python -m pip` 명령어를 사용하여 현재 Python 환경에 라이브러리를 설치하였다.

```powershell
python -m pip install requests
```

---

## 3. Windows 한글 인코딩 오류

### 문제 상황
Python에서 Git diff 결과를 가져오는 과정에서 다음 오류가 발생하였다.

```text
UnicodeDecodeError
AttributeError: 'NoneType' object has no attribute 'strip'
```

### 원인
UTF-8로 작성된 Git diff 내용을 Python이 Windows 환경의 기본 인코딩인 CP949로 해석하면서 오류가 발생하였다.

### 해결 방법
`subprocess.run()`에 다음 옵션을 추가하였다.

```python
encoding="utf-8",
errors="replace",
```

수정 이후 Git diff 수집과 AI 커밋 메시지 생성에 성공하였다.

---

## 4. Python 모듈 탐색 오류

### 문제 상황
단위 테스트 파일을 실행했을 때 다음 오류가 발생하였다.

```text
ModuleNotFoundError: No module named 'mission_code'
```

### 원인
Python 파일을 직접 실행하면서 프로젝트 루트가 기본 모듈 탐색 경로에 포함되지 않았다.

### 해결 방법
프로젝트 루트에서 `-m` 옵션을 사용하여 모듈 방식으로 실행하였다.

```powershell
python -m mission_code.test_validation
python -m mission_code.test_exceptions
```

---

## 5. 기존 단위 테스트 실패

### 문제 상황
프로그램에 새로운 CLI 옵션과 PR 출력 형식을 추가한 이후 기존 단위 테스트에서 오류가 발생하였다.

### 원인
기존 테스트 코드가 변경된 PR 템플릿과 프로그램 구조를 반영하지 못하였다. 또한 Mock 객체가 참조하는 모듈 경로가 올바르지 않았다.

### 해결 방법
PR 출력 형식에 맞게 테스트 데이터를 변경하고 Mock 객체의 참조 경로를 `mission_code.main`으로 수정하였다.

추가된 CLI 옵션, 출력 길이 제한, 안전 모드에 대한 테스트도 작성하였다.

### 최종 테스트 결과

| 테스트 항목 | 전체 | 성공 | 실패 |
|---|---:|---:|---:|
| Validation | 20 | 20 | 0 |
| Exception | 17 | 17 | 0 |
| 합계 | 37 | 37 | 0 |

총 37개의 단위 테스트가 모두 정상적으로 통과하였다.

---

## 6. 종합 소감

이번 프로젝트를 진행하면서 운영체제에 따른 Python 실행 환경의 차이, 환경변수, 문자 인코딩, 모듈 탐색 경로 및 단위 테스트의 중요성을 이해하였다.

오류가 발생했을 때 오류 메시지를 확인하고 발생 원인을 분석한 후 해결하는 과정을 경험하였다.