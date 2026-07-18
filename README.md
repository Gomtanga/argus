# Argus — Evidence-Audited Deep Web Research

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/standard-Agent%20Skills-blue)](https://agentskills.io/specification)
[![Codex + OpenCode](https://img.shields.io/badge/clients-Codex%20%7C%20OpenCode-4c8bf5)]()
[![Version](https://img.shields.io/badge/version-5.1.0-brightgreen)]()

Argus는 최신성·비교·추천·벤치마크처럼 단순 검색으로는 신뢰하기 어려운 질문을 위해 만든 심층 웹 리서치 스킬입니다. v5는 검색 횟수 중심의 고정 4단계 절차를 **주장 단위 증거 감사**와 **적응형 연구 예산**으로 교체했습니다.

v5.1은 여섯 개 교차 도메인 forward test에서 확인된 결함을 반영해
구현·아키텍처·추천을 서로 다른 정확성 계약으로 검증합니다. 특히
문서에서 찾은 코드와 실제 실행 결과를 분리하고, 아키텍처 권고의
반전 조건, Argus가 제안한 정책 임계값, 고위험 의사결정의 전문 검토
경계를 명시합니다.

핵심 목표는 “출처가 많은 답”이 아니라 다음 질문에 답할 수 있는 보고서입니다.

- 이 주장은 정확히 어떤 출처의 어느 근거에 기대는가?
- 출처가 설명하는 엔티티·버전·날짜가 정말 같은가?
- 여러 URL이 사실은 같은 보도자료를 복제한 것은 아닌가?
- 숫자의 단위·측정 조건·평가 주체가 비교 가능한가?
- 최종 문장뿐 아니라 조사 과정도 감사 가능한가?

## v5의 9가지 개선

1. **Scope Contract + Entity-Version Lock** — 유사 이름, 버전, 모달리티, API/가중치 공개 상태를 분리합니다.
2. **작업 유형과 출력 깊이 분리** — 구현/아키텍처/리서치 구조와 Compact/Standard/Audit 깊이를 독립 선택합니다.
3. **적응형 복잡도 예산** — breadth, logical nesting, exploration을 따로 평가하고 고정 검색 횟수를 제거합니다.
4. **증거 지향 반복 검색** — discover → acquire → challenge → resolve 루프를 필요한 만큼만 수행합니다.
5. **Evidence Ledger + Metric Fact Card** — 주요 주장과 숫자를 합성 전에 구조화합니다.
6. **충돌·격차 루프** — 날짜·버전·평가 설정 차이를 먼저 해결하고 남은 불확실성을 보존합니다.
7. **독립 Citation Audit** — 인용 존재 여부가 아니라 entailment, completeness, source-role fit을 검사합니다.
8. **Trajectory + Web Security Audit** — 조사 경로와 프롬프트 인젝션/검색 조작 대응을 함께 평가합니다.
9. **3단계 출력 모드** — 질문의 위험도와 사용 목적에 맞춰 Compact, Standard, Audit로 렌더링합니다.

## v5.1 교차 도메인 보강

- **Implementation 상태 계약** — Documented, Statically checked, Executed,
  Observed, Not run을 구분하고 상태형 파이프라인의 checkpoint/replay
  불변식을 확인합니다.
- **Architecture Decision Card** — 경계·가정·품질속성·실패모드와 함께
  어떤 조건에서 권고가 뒤집히는지 기록합니다.
- **Recommendation provenance** — 외부 기관 권고와 Argus synthesis,
  출처가 있는 기준과 Argus가 제안한 임계값을 분리합니다.
- **Risk/reversibility gate** — 의료·법률·재무·안전·핵심 인프라의
  통제기관, 직접성, 위해, 가역성, 필수 검토자를 별도 점검합니다.
- **Shape-aware validator** — 굵은 pseudo-heading과 결합 섹션을 인식하고,
  표 안의 미인용 수치, Compact 길이, Python/JSON fence 구문,
  shape/risk 필수 섹션, state-test 증거, stale upsert/checkpoint/terminal-cursor
  위험을 검사하고 JSON 출력에 최종 보고서 SHA-256을 남깁니다.

## 출력 모드

| 모드 | 적합한 요청 | 결과 |
|---|---|---|
| **Compact** | 좁고 저위험인 사실 확인, 짧은 답 요청 | 직접 답변 + 핵심 근거 2–5개 + 필요한 주의점 |
| **Standard** | 기본값, 비교·추천·최신 제품 조사 | 요약 + 구조화 분석 + 충돌/한계 + 출처 메모 |
| **Audit** | 고위험·논쟁적·벤치마크 중심 조사 | Standard + Entity-Version Lock + Claim Matrix + Metric Cards + 출처 투명성 보고서 |

## 설치

저장소 루트가 하나의 표준 Agent Skill입니다. 폴더 이름은 frontmatter의 `name: argus`와 동일해야 합니다.

### Codex

```bash
git clone https://github.com/Gomtanga/argus.git ~/.codex/skills/argus
```

`agents/openai.yaml`은 Codex UI 메타데이터를 제공합니다. 스킬 본문과 참조 파일은 다른 클라이언트에서도 동일하게 사용됩니다.

### OpenCode

OpenCode 공식 탐색 경로 중 하나에 설치합니다.

```bash
# 글로벌
git clone https://github.com/Gomtanga/argus.git ~/.config/opencode/skills/argus

# 또는 여러 Agent Skills 클라이언트가 공유하는 글로벌 경로
git clone https://github.com/Gomtanga/argus.git ~/.agents/skills/argus

# 프로젝트 전용 위치는 <project>/.opencode/skills/argus
```

[OpenCode 공식 Agent Skills 문서](https://opencode.ai/docs/ko/skills/)에 따르면 OpenCode는 `.opencode/skills/`, `~/.config/opencode/skills/`, `.agents/skills/`, `~/.agents/skills/`의 `SKILL.md`를 탐색합니다. 별도 변환 파일이나 OpenCode 전용 fork는 필요하지 않습니다.

## Firecrawl 설정

Argus의 방법론은 특정 도구에 종속되지 않지만, Firecrawl CLI를 사용할 수 있으면 검색과 본문 추출 경로로 우선 사용합니다.

```bash
npm install -g firecrawl-cli
firecrawl login --api-key '<key>'
firecrawl --status
firecrawl scrape 'https://example.com/' -o .firecrawl/canary.md
```

저장형 로그인을 권장합니다. 오래된 `FIRECRAWL_API_KEY` 또는 `FIRECRAWL_API_URL` 환경 변수가 저장 자격 증명을 덮어쓸 수 있으므로, 인증 문제는 실제 키 값을 출력하지 않고 provenance와 canary scrape로 확인합니다. 자세한 내용은 [tool-setup.md](references/tool-setup.md)를 참고하세요.

## 저장소 구조

```text
argus/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── planning-and-budgets.md
│   ├── task-shape-contracts.md
│   ├── evidence-ledger.md
│   ├── citation-audit.md
│   ├── evaluation-rubric.md
│   ├── web-security.md
│   └── tool-setup.md
├── scripts/
│   └── validate_report.py
├── tests/
│   └── test_validate_report.py
├── evaluations/
│   └── 2026-07-cross-domain.md
├── LICENSE
└── README.md
```

루트 `SKILL.md`는 라우터와 필수 규칙만 담고, 세부 절차는 한 단계 아래 `references/`에서 필요할 때 읽습니다. 이는 Agent Skills의 progressive disclosure 구조와 Codex/OpenCode 양쪽에 맞습니다.

교차 도메인 forward test, 독립 채점, 실패 재현과 잔존 한계는
[2026-07 cross-domain evaluation](evaluations/2026-07-cross-domain.md)에 기록했습니다.

## 보고서 검증

```bash
python3 scripts/validate_report.py report.md --mode standard
python3 scripts/validate_report.py report.md --mode standard \
  --shape implementation --risk moderate --strict
python3 scripts/validate_report.py report.md --mode audit --shape research \
  --risk high --ledger ledger.json --strict
python3 -m unittest discover -s tests -v
```

검증기는 클릭 불가능한 `[web:N]`, 참조 번호 재매핑, Audit/shape/risk
필수 섹션, 표 안의 미인용 수치, Compact 길이, Python/JSON fence 구문,
ledger 필드/URL 불일치, 흔한 API 키 노출을 찾습니다. 인용이 실제로
주장을 뒷받침하는지 또는 코드가 올바른 상태 전이를 구현하는지는
정규식과 파서만으로 판단할 수 없으므로 [citation-audit.md](references/citation-audit.md)와
[task-shape-contracts.md](references/task-shape-contracts.md)의 의미·실행 검사를 함께 수행해야 합니다.

## 호환성 원칙

- `SKILL.md` frontmatter는 표준 필수 필드인 `name`과 `description`만 사용합니다.
- 상세 자료는 `references/`, 실행 가능한 검증기는 `scripts/`에 둡니다.
- 참조는 루트에서 한 단계 깊이만 사용합니다.
- 클라이언트 전용 설정은 핵심 스킬과 분리합니다.
- API 키, 쿠키, `.env`, Firecrawl 캐시는 저장소에 포함하지 않습니다.
- v5.1 릴리스 트리는 Agent Skills 구조 검증과 OpenCode 1.17.4의
  `skills.paths` 탐색으로 확인했습니다. 모델 제공자 실행 가능 여부는
  스킬 형식 호환성과 별도로 취급합니다.

## 라이선스

MIT License. 자세한 내용은 [LICENSE](LICENSE)를 확인하세요.
