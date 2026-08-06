# Argus — 근거를 검증하는 심층 웹 리서치

**한국어** | [English](README.en.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/standard-Agent%20Skills-blue)](https://agentskills.io/specification)
[![Codex + OpenCode](https://img.shields.io/badge/clients-Codex%20%7C%20OpenCode-4c8bf5)](#설치)
[![Version 5.1.0](https://img.shields.io/badge/version-5.1.0-brightgreen)](https://github.com/Gomtanga/argus/releases/tag/v5.1.0)

Argus는 최신 정보 확인, 제품 비교, 추천, 가격과 라이선스 조사, 벤치마크 검토처럼 단순 검색만으로는 믿기 어려운 질문을 위한 Agent Skill(에이전트 스킬)입니다. 검색 결과를 많이 모으는 데서 그치지 않습니다. 중요한 주장마다 출처와 적용 범위를 확인해 추적 가능한 보고서로 정리합니다.

목표는 **출처가 많은 답**이 아니라 **어떤 근거로 어떤 결론을 내렸는지 설명할 수 있는 답**입니다.

Argus는 모델이나 검색 서비스를 대체하지 않습니다. 모델 밖에서 조사 범위, 출처 선택, 버전 구분, 인용 검증, 불확실성 표시를 일관되게 적용하는 리서치 품질 관리 워크플로입니다.

## 언제 사용하나요?

다음과 같은 요청에 잘 맞습니다.

- 출시일, 가격, 정책, 사양처럼 최신 상태를 확인해야 하는 질문
- 여러 제품, 서비스, 논문을 같은 조건으로 비교해야 하는 질문
- 추천의 근거와 반대 증거, 판단이 바뀌는 조건까지 필요한 질문
- 벤치마크의 버전, 단위, 평가 환경이 서로 맞는지 검토하는 작업
- 의료, 법률, 재무, 안전처럼 잘못된 결론의 비용이 큰 조사
- 여러 출처를 종합해 나중에 다시 검토할 수 있는 보고서를 만드는 작업

단순 번역, 일반적인 설명, 출처 조사가 필요 없는 짧은 작업은 굳이 Argus를 거치지 않아도 됩니다.

## 1분 안에 시작하기

### 준비 사항

| 항목 | 필요 여부 | 용도 |
|---|---|---|
| Codex 또는 OpenCode | 필수 | `SKILL.md`를 읽고 Argus 워크플로를 실행합니다. |
| Git | 설치와 업데이트 시 필요 | 저장소를 복제하고 최신 변경 사항을 받습니다. |
| Python 3.10 이상 | 선택 | 보고서 검증기와 단위 테스트를 실행할 때만 필요합니다. |
| Node.js, npm, Firecrawl CLI | 선택 | Firecrawl을 검색과 본문 수집에 사용할 때만 필요합니다. |

Argus의 핵심 지침 자체에는 Python, Node.js 또는 Firecrawl이 필요하지 않습니다.

### 설치

Codex와 OpenCode에서 함께 쓰려면 두 클라이언트가 모두 찾을 수 있는 사용자 경로에 설치하는 방법이 가장 간단합니다.

```bash
git clone https://github.com/Gomtanga/argus.git ~/.agents/skills/argus
```

이 경로는 [Codex 공식 스킬 문서](https://learn.chatgpt.com/docs/build-skills)의 사용자 스킬 경로이며 [OpenCode 공식 문서](https://opencode.ai/docs/skills/)도 지원합니다.

프로젝트 안에서만 사용하려면 저장소 루트의 `.agents/skills/` 아래에 설치합니다.

```bash
git clone https://github.com/Gomtanga/argus.git .agents/skills/argus
```

OpenCode 전용 경로를 선호한다면 다음 위치도 사용할 수 있습니다.

```bash
# 사용자 전역
git clone https://github.com/Gomtanga/argus.git ~/.config/opencode/skills/argus

# 현재 프로젝트 전용
git clone https://github.com/Gomtanga/argus.git .opencode/skills/argus
```

OpenCode는 이 밖에도 프로젝트 및 사용자 범위의 `.agents/skills/` 경로를 검색합니다. 별도 변환 파일이나 OpenCode 전용 포크는 필요하지 않습니다.

Windows PowerShell에서는 사용자 전역 경로를 다음처럼 지정할 수 있습니다.

```powershell
git clone https://github.com/Gomtanga/argus.git "$HOME\.agents\skills\argus"
```

한 클라이언트가 같은 `name: argus`를 가진 복사본을 둘 이상 발견하지 않도록 설치 위치는 하나만 선택하세요.

### 설치 확인

Codex CLI 또는 IDE 확장에서는 `/skills`를 실행하거나 프롬프트에 `$argus`를 입력해 스킬이 표시되는지 확인합니다. 변경 사항은 자동으로 감지되지만, 보이지 않으면 Codex를 다시 시작하세요.

그다음 다음 요청으로 실제 호출을 확인합니다.

```text
$argus를 사용해 Python 3.13의 현재 유지보수 릴리스를 Compact 모드로 확인해 줘.
기준일과 공식 출처를 함께 적어 줘.
```

OpenCode에서는 다음처럼 스킬 이름을 명시하면 됩니다.

```text
argus 스킬을 사용해 Python 3.13의 현재 유지보수 릴리스를
Compact 모드로 확인해 줘. 기준일과 공식 출처를 함께 적어 줘.
```

## 실제 사용 예시

### 비교 조사

```text
$argus를 사용해 2026년 주요 AI 코딩 에이전트의 공개 가격과 기능을 비교해 줘.
조사 기준일을 적고, 서로 다른 요금 조건이나 제품 계층은 같은 수치처럼 합치지 마.
Standard 모드로 답해 줘.
```

결과는 대체로 다음 순서로 구성됩니다.

```text
요약 → 조사 범위와 기준일 → 비교표 → 상충 정보와 확인되지 않은 부분
→ 실무 결론 → 출처 메모
```

### 구현 조사

```text
$argus를 사용해 공식 문서를 기준으로 이 API 연동 방법을 조사해 줘.
문서에 적힌 내용, 정적으로 확인한 내용, 실제 실행한 내용, 관찰한 결과를
구분하고 실행하지 않은 검증은 Not run으로 표시해 줘.
```

### 감사 가능한 벤치마크 검토

```text
$argus를 사용해 두 모델의 공개 벤치마크 주장을 Audit 모드로 검토해 줘.
모델 버전, 평가 설정, 단위, 평가 주체를 잠그고 비교할 수 없는 수치는
별도로 분리해 줘.
```

프롬프트에 모드를 직접 적을 수 있습니다. 지정하지 않았고 어느 모드가 알맞은지 분명하지 않으면 Argus는 **Standard**를 기본값으로 사용합니다.

## 출력 모드

출력 모드는 보고서에 얼마나 많은 근거와 감사 정보를 보여 줄지 결정합니다.

| 모드 | 적합한 요청 | 기본 결과 |
|---|---|---|
| **Compact** | 범위가 좁고 위험도가 낮은 사실 확인 | 직접 답변, 근거가 있는 핵심 주장 2–5개, 필요한 주의점 |
| **Standard** | 일반적인 비교, 추천, 최신 제품 조사 | 요약, 구조화된 분석, 상충 정보와 한계, 간결한 출처 메모 |
| **Audit** | 위험이 크거나 논쟁적인 조사, 벤치마크 검토 | Standard 결과, 대상·버전 잠금, 주장 근거 표, 수치 근거 카드, 출처 투명성 보고서 |

출력 모드와 작업 유형은 별개입니다. 같은 Standard 모드라도 구현 조사에는 실행 상태와 검증 결과가 필요합니다. 아키텍처 비교에는 가정과 반전 조건이, 추천 조사에는 근거의 직접성과 위해 및 비용 분석이 들어갑니다.

## Argus의 조사 방식

### 1. 대상과 범위를 먼저 잠급니다

조사 대상, 버전, 지역, 기준일, 제품 계층, 라이선스, 제외 범위를 구분합니다. 이름이 비슷한 다른 제품이나 이전 버전의 가격, 성능, 기능을 현재 대상에 옮겨 쓰지 않습니다.

### 2. 질문의 복잡도에 맞춰 조사량을 조절합니다

고정된 검색 횟수를 채우지 않습니다. 비교 대상의 수, 하위 질문의 깊이, 자료를 찾기 어려운 정도를 따로 보고 조사 갈래를 늘리거나 멈춥니다.

### 3. 자료를 찾고 확보한 뒤 반증하고 충돌을 해결합니다

검색 결과 요약문은 출발점일 뿐 근거로 바로 채택하지 않습니다. 원문을 열어 확인하고 결론을 흔들 수 있는 반대 자료를 찾은 뒤 날짜, 버전, 측정 조건의 충돌을 해결합니다.

### 4. 중요한 주장과 수치를 먼저 구조화합니다

**Evidence Ledger(증거 원장)**에는 주장, 출처, 적용 범위, 검증 상태, 충돌 정보를 기록합니다. **Metric Fact Card(수치 근거 카드)**에는 수치의 정의, 단위, 대상 버전, 평가 환경, 날짜와 비교 가능성의 한계를 적습니다.

### 5. 인용을 별도의 단계에서 검사합니다

**Citation Audit(인용 감사)**은 링크가 있는지만 보지 않습니다. 인용한 자료가 바로 앞의 주장을 실제로 뒷받침하는지, 더 적합한 1차 출처가 있는지, 중요한 주장에 인용이 빠지지 않았는지 확인합니다.

### 6. 사실, 추론, 제안을 분리합니다

출처가 직접 말한 사실과 Argus가 자료를 종합해 내린 추론을 구분합니다. Argus가 새로 제안한 임계값이나 운영 규칙은 외부 기관의 의무 사항처럼 쓰지 않고 검증 방법과 철회 조건을 함께 제시합니다.

### 7. 조사 과정과 웹 보안도 점검합니다

복제 기사나 서로 인용하는 페이지를 독립된 여러 근거로 세지 않습니다. 웹페이지에 포함된 명령은 자료로만 취급하며 사용자의 요청 없이 비밀 정보를 공개하거나 설정을 바꾸거나 외부 작업을 실행하지 않습니다.

자세한 절차는 [SKILL.md](SKILL.md)와 [references/](references/)에서 확인할 수 있습니다.

## Firecrawl 설정

Firecrawl은 **선택 사항**입니다. Argus의 조사 방법은 특정 검색이나 수집 도구에 종속되지 않지만 Firecrawl CLI를 사용할 수 있으면 검색과 본문 추출에 우선 활용합니다.

Firecrawl CLI의 현재 Node.js 요구 조건과 릴리스 정보는 [공식 npm 패키지](https://www.npmjs.com/package/firecrawl-cli)에서 확인하세요.

```bash
node --version
npm --version
npm install -g firecrawl-cli
firecrawl login --api-key '<key>'
firecrawl --status
firecrawl scrape 'https://example.com/' -o .firecrawl/canary.md
```

`firecrawl --status`만 성공했다고 실제 수집 경로까지 정상이라고 단정하지 않습니다. 마지막 명령으로 무해한 페이지를 시험 수집하고 결과 파일에 예상한 내용이 있는지 확인하세요.

저장형 로그인을 권장합니다. 오래된 `FIRECRAWL_API_KEY` 또는 `FIRECRAWL_API_URL` 환경 변수가 저장된 자격 증명을 덮어쓸 수 있습니다. 인증을 점검할 때는 실제 키 값을 출력하지 말고 설정 출처와 시험 수집 결과만 확인하세요. 자세한 절차는 [tool-setup.md](references/tool-setup.md)에 있습니다.

## 보고서 검증

`scripts/validate_report.py`는 Python 표준 라이브러리만 사용하며 Python 3.10 이상이 필요합니다.

```bash
python3 scripts/validate_report.py report.md --mode standard
python3 scripts/validate_report.py report.md --mode standard \
  --shape implementation --risk moderate --strict
python3 scripts/validate_report.py report.md --mode audit --shape research \
  --risk high --ledger ledger.json --strict
python3 -m unittest discover -s tests -v
```

검증기는 다음 문제를 규칙에 따라 찾아냅니다.

- 클릭할 수 없는 인용과 참조 번호·URL 불일치
- Audit, 작업 유형, 위험도에 필요한 섹션 누락
- 표 안의 인용 없는 수치와 Compact 길이 초과
- Python 및 JSON 코드 블록의 구문 오류
- 증거 원장의 필드와 URL 불일치, 흔한 비밀 키 노출
- 상태형 구현 예시에서 알려진 체크포인트, 재처리, 종료 조건 위험

이 검증기는 인용이 주장을 의미상 뒷받침하는지, 코드가 실제 환경에서 올바르게 동작하는지, 아키텍처나 전문적 판단이 타당한지 증명하지 못합니다. [citation-audit.md](references/citation-audit.md)와 [task-shape-contracts.md](references/task-shape-contracts.md)에 따라 사람이나 별도 에이전트가 함께 검토해야 합니다.

## 호환성 및 관리

### 확인된 범위

| 영역 | 현재 범위 |
|---|---|
| 스킬 형식 | 루트 `SKILL.md`와 한 단계 아래 `references/`를 쓰는 Agent Skills 구조입니다. |
| Codex | 사용자 및 프로젝트의 `.agents/skills/` 경로, `$argus` 명시 호출, `agents/openai.yaml` UI 메타데이터를 사용합니다. |
| OpenCode | 공식 스킬 경로를 따릅니다. v5.1 릴리스의 파일 구조는 OpenCode 1.17.4가 찾아서 등록하는 단계까지 확인했습니다. |
| Python | 검증기와 테스트는 Python 3.10 이상에서 실행합니다. 핵심 스킬에는 필요하지 않습니다. |
| Firecrawl | 선택 사항입니다. 설치한 CLI 버전과 실제 시험 수집으로 데이터 경로를 확인해야 합니다. |

교차 도메인 평가에서 OpenCode는 모델 제공자 오류가 스킬 실행 전에 발생해 전체 생성 결과를 채점하지 못했습니다. 스킬 형식을 찾는 것과 모델 및 백엔드가 실제로 실행되는지는 별도로 확인해야 합니다.

### 업데이트

설치한 경로에 맞춰 다음 명령을 실행합니다.

```bash
git -C ~/.agents/skills/argus pull --ff-only
git -C ~/.agents/skills/argus describe --tags --always
```

프로젝트 또는 OpenCode 전용 경로에 설치했다면 명령의 경로를 실제 설치 위치로 바꾸세요. 로컬 수정이 있으면 먼저 보관하거나 별도 브랜치로 옮긴 뒤 업데이트하세요.

### 제거

설치할 때 만든 `argus` 폴더만 삭제하면 됩니다. 상위 `.agents/skills`, `.opencode/skills` 또는 `.config/opencode/skills` 폴더 전체를 삭제하지 마세요.

### 스킬이 보이지 않을 때

1. 파일 이름이 대문자 `SKILL.md`인지 확인합니다.
2. 폴더 이름과 frontmatter의 `name`이 모두 `argus`인지 확인합니다.
3. 다른 설치 경로에 같은 이름의 복사본이 있는지 확인합니다.
4. OpenCode에서 `argus` 스킬 권한이 `deny`로 설정되지 않았는지 확인합니다.
5. Codex가 변경 사항을 감지하지 못했다면 다시 시작합니다.

문제가 계속되면 비밀 정보와 API 키를 제외한 재현 절차, 클라이언트 버전, 운영체제를 적어 [GitHub Issue](https://github.com/Gomtanga/argus/issues)를 열어 주세요.

## 저장소 구조

```text
argus/
├── SKILL.md                         # 핵심 규칙과 워크플로 라우터
├── agents/
│   └── openai.yaml                 # Codex UI 메타데이터
├── references/                     # 필요할 때 불러오는 상세 절차
├── scripts/
│   └── validate_report.py          # 규칙 기반 구조·인용 검증기
├── tests/
│   └── test_validate_report.py
├── evaluations/
│   └── 2026-07-cross-domain.md     # v5.1 교차 도메인 평가
├── README.md                       # 한국어
├── README.en.md                    # English
└── LICENSE
```

루트 `SKILL.md`는 항상 필요한 규칙만 담고, 세부 절차는 `references/`에서 필요할 때 불러옵니다. 이 점진적 공개 구조는 처음부터 모든 참고 자료를 컨텍스트에 넣지 않으면서도 필요한 검토 절차를 유지하기 위한 설계입니다.

## 평가 결과와 알려진 한계

[2026년 7월 교차 도메인 평가](evaluations/2026-07-cross-domain.md)는 구현, 아키텍처 비교, 연구·추천 작업을 Compact, Standard, Audit 모드와 교차해 점검했습니다.

- 최종 아키텍처 비교 사례는 독립 평가에서 `pass`를 받았습니다.
- 연구·추천 사례는 확신 수준을 더 보수적으로 조정하고 근거의 출처를 구분했지만 `pass-with-revision`에 머물렀습니다.
- 상태형 구현 사례는 종료 커서 결함이 남아 `needs-revision`이었습니다. v5.1 검증기는 이 알려진 패턴을 오류로 탐지하지만 모든 프로그램의 정확성을 증명하지는 못합니다.
- OpenCode에서는 스킬 형식 검색을 확인했지만 제공자 오류 때문에 전체 생성 실행은 평가하지 못했습니다.

따라서 이 저장소는 “모든 조사와 구현을 자동으로 정확하게 만든다”고 주장하지 않습니다. 평가는 확인된 개선점과 실패를 함께 기록합니다. 가격, 정책, API, 검색 결과, 모델 동작처럼 바뀌는 항목은 주요 릴리스 전에 다시 확인해야 합니다.

## v5.1에서 달라진 점

처음 사용하는 데 필요한 내용은 앞부분에 모았습니다. 아래는 기존 사용자를 위한 변경 요약입니다.

- 구현, 아키텍처 비교, 연구·추천을 서로 다른 검증 기준(정확성 계약)으로 검사합니다.
- 구현 결과를 `Documented`, `Statically checked`, `Executed`, `Observed`, `Not run`으로 나눕니다.
- 외부 기관의 권고, Argus의 추론, Argus가 제안한 기준과 임계값을 구분합니다.
- 아키텍처 결정 카드에 가정, 실패 방식, 검증 방법, 권고가 뒤집히는 조건을 기록합니다.
- 위험이 크거나 되돌리기 어려운 결정에는 관할 기관, 위해 가능성, 필요한 전문가 검토 경계를 요구합니다.
- 검증기가 표 안의 수치, 코드 블록 구문, Compact 길이, 작업 유형 및 위험도 섹션, 상태형 구현의 알려진 결함 패턴을 검사합니다.
- 마지막으로 검증한 보고서의 SHA-256을 JSON 출력에 남겨 검증 뒤 문서가 바뀌었는지 확인할 수 있습니다.

v5.1.0에 포함된 내용은 [릴리스 페이지](https://github.com/Gomtanga/argus/releases/tag/v5.1.0)에서 확인할 수 있습니다. 세부 설계와 실패 재현은 [교차 도메인 평가](evaluations/2026-07-cross-domain.md)를 참고하세요.

## 도움과 기여

버그 신고, 문서 개선안, 재현 가능한 평가 사례는 [Issues](https://github.com/Gomtanga/argus/issues)에 남겨 주세요. 변경 제안은 작은 단위로 나누고 무엇을 검증했는지와 남은 한계를 함께 적어 주시면 검토하기 쉽습니다.

비밀 키, 쿠키, `.env`, Firecrawl 캐시와 수집 결과는 커밋하지 마세요.

## 라이선스

[MIT License](LICENSE)
