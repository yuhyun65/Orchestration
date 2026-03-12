# Agentic Coding 오케스트레이션 7계층 문서 생성 웹앱 설계서

## 1) 목표와 범위

이 웹앱의 목적은 사용자가 폼에 항목별 정보를 입력하면, **Agentic Coding 오케스트레이션 7계층**에 맞춘 `agent.md` 문서 세트를 자동 생성하는 것입니다.

생성 대상(기본):
- `01-intake-agent.md`
- `02-router-planner-agent.md`
- `03-tool-resource-agent.md`
- `04-execution-runtime-agent.md`
- `05-memory-state-agent.md`
- `06-governance-safety-agent.md`
- `07-evaluation-observability-agent.md`
- `00-master-orchestration.md` (전체 통합 요약)

핵심 원칙:
- 자연어 요청을 바로 실행하지 않고 **구조화(Task Spec)** 후 진행
- 계획 없는 수정 금지, 검증 없는 종료 금지
- read/write/execute 권한 분리
- 단계별 산출물(JSON + Markdown) 저장

---

## 2) 사용자 시나리오

### 주요 사용자
- 플랫폼/개발 생산성 팀
- AI 코딩 에이전트 운영자
- 보안/거버넌스 담당자

### 대표 플로우
1. 사용자가 웹앱에서 새 오케스트레이션 프로젝트를 생성
2. 7개 계층 입력 폼에 항목별 정보 입력
3. “초안 생성” 클릭
4. 앱이 계층별 `agent.md`와 통합 문서를 생성
5. 사용자가 미리보기에서 수정
6. “내보내기” 클릭 시 ZIP/Git 브랜치/PR 본문 템플릿으로 출력

---

## 3) 정보 구조(입력 스키마)

입력은 한 번의 자유 입력이 아니라, 계층별 구조화 필드를 권장합니다.

### 3.1 공통 메타
- 프로젝트명
- 저장소/브랜치
- 도메인(백엔드/프론트/모바일/ML)
- 보안 등급
- 적용 환경(dev/stage/prod)

### 3.2 7계층 필드

#### (1) Intake
- 목표(Objective)
- 제약(언어, 프레임워크, 변경 금지 범위)
- 성공 조건(SLO/품질 기준)
- 기한/예산
- 승인 필요 조건

#### (2) Router/Planner
- 작업 분류 기준(버그/리팩터/성능/보안 등)
- 분해 규칙(최대 task 크기, LOC 제한)
- 계획 산출물 템플릿
- 롤백 요구사항

#### (3) Tool/Resource
- 허용 도구 목록(read/write/execute/external)
- 금지 도구 목록
- MCP Resource URI 규칙
- Prompt 템플릿 선택

#### (4) Execution Runtime
- 실행 환경 종류(로컬 샌드박스/컨테이너/원격 워커)
- 타임아웃/CPU/RAM 제한
- 네트워크 정책
- 비밀정보 마스킹 정책

#### (5) Memory/State
- Working/Task/Project memory 저장 방식
- compaction 규칙(요약 주기/보존 기간)
- 상태 버전 정책
- 실패 로그 분류

#### (6) Governance/Safety
- 권한 정책(read/write/execute)
- 경로 기반 보호 규칙(예: infra/, auth/)
- 승인 게이트(low/medium/high risk)
- 감사 로그 항목

#### (7) Evaluation/Observability
- KPI 목록
- 추적 수집 주기
- 대시보드 지표 정의
- 회고/개선 루프

---

## 4) 생성 산출물 명세

### 4.1 계층별 문서 템플릿(공통 섹션)
각 `xx-*-agent.md`는 아래 공통 섹션을 가집니다.
1. Role & Responsibility
2. Input Schema
3. Decision Rules
4. Tool Access Policy
5. Output Contract (JSON)
6. Failure Taxonomy
7. Retry & Escalation
8. Human Approval Gate
9. Audit Log Fields

### 4.2 통합 문서(마스터)
`00-master-orchestration.md`는 다음을 포함합니다.
- 전체 제어 흐름(1~9 단계)
- 에이전트 간 handoff 계약
- 정책 테이블(권한/승인/리스크)
- 운영 체크리스트
- 장애 복구 시나리오

### 4.3 구조화 JSON 산출물
문서와 함께 아래 JSON도 생성합니다.
- `exploration_report.schema.json`
- `change_plan.schema.json`
- `validation_report.schema.json`
- `risk_report.schema.json`

---

## 5) 시스템 아키텍처 제안

## 5.1 컴포넌트
- **Frontend (Next.js/React)**: 입력 폼, 미리보기, diff 뷰어
- **Orchestrator API (FastAPI)**: 스키마 검증, 생성 파이프라인 실행
- **Template Engine (Jinja2/Handlebars)**: 계층별 문서 렌더링
- **Policy Engine (OPA 또는 규칙 엔진)**: 승인/권한 평가
- **Storage (PostgreSQL + Object Storage)**: 버전, 로그, 산출물 저장
- **Queue Worker (Celery/RQ)**: 비동기 문서 생성/검증

### 5.2 권장 배포
- 웹: stateless
- API: stateless + JWT 인증
- Worker: job queue 기반 수평 확장
- DB: PostgreSQL
- 파일: S3 호환 저장소

---

## 6) 데이터 모델(초안)

### 6.1 주요 테이블
- `projects(id, name, repo_url, default_branch, created_at)`
- `orchestration_specs(id, project_id, version, payload_json, status)`
- `generated_docs(id, spec_id, layer, filename, content_md, checksum)`
- `approval_records(id, spec_id, gate, approver, decision, reason, created_at)`
- `run_logs(id, spec_id, stage, level, message, metadata_json, created_at)`

### 6.2 상태 머신
`draft -> validated -> generated -> reviewed -> approved -> exported`

---

## 7) API 설계(예시)

- `POST /api/specs` : 7계층 입력 저장
- `POST /api/specs/{id}/validate` : 스키마/정책 검증
- `POST /api/specs/{id}/generate` : 문서 생성 실행
- `GET /api/specs/{id}/documents` : 생성 문서 조회
- `POST /api/specs/{id}/approve` : 승인 게이트 처리
- `GET /api/specs/{id}/export?type=zip|git|pr` : 내보내기

응답은 가능하면 결정적 구조(JSON Schema 고정)를 유지합니다.

---

## 8) 프론트엔드 화면 설계

1. **프로젝트 대시보드**
   - 최근 생성 스펙
   - 승인 대기 항목
   - KPI 위젯

2. **스펙 입력 워크벤치**
   - 좌측: 7계층 탭 폼
   - 우측: 실시간 미리보기 + 경고(누락 필드)

3. **검증/승인 화면**
   - 정책 위반 목록
   - 리스크 레벨 자동 산정
   - 승인/반려 코멘트

4. **산출물 뷰어**
   - Markdown 렌더링
   - 버전 비교(diff)
   - 내보내기(Zip/Git/PR 템플릿)

---

## 9) 문서 생성 로직(핵심)

### 9.1 파이프라인
1. Intake payload 수신
2. JSON Schema 검증
3. 위험도 계산
4. 계층별 템플릿 바인딩
5. 교차 검증(예: Governance 정책과 Tool 권한 충돌 확인)
6. 통합 마스터 문서 렌더링
7. 결과 저장 및 버전 태깅

### 9.2 품질 게이트
- 필수 항목 누락 시 생성 차단
- high risk + 승인 없음 => export 차단
- 금지 경로 수정 허용 시도 => 정책 오류

---

## 10) 실패 분류 및 재시도 정책

### 실패 Taxonomy
- `context_miss`
- `invalid_schema`
- `policy_violation`
- `template_binding_error`
- `conflicting_constraints`
- `environment_failure`

### 재시도
- 템플릿 렌더링 실패: 자동 1회 재시도
- 정책 충돌: 사용자 수정 요청 후 재검증
- 환경 장애: 지수 백오프 + 최대 3회
- 동일 실패 반복: Planner 단계로 강제 되돌림

---

## 11) 보안/거버넌스 요구사항

- SSO/OIDC 인증
- RBAC(작성자/검토자/승인자)
- 민감 정보 마스킹(토큰, 키, 비밀번호 패턴)
- 감사 로그 불변 저장(append-only 권장)
- 승인 게이트 우회 불가 설계

권한 원칙:
- read 기본 허용(프로젝트 범위)
- write/execute/export는 정책 기반 제한
- push/merge/deploy 권한은 사람 승인 필수

---

## 12) KPI/관측 설계

필수 KPI:
- task success rate
- first-pass validation success rate
- policy rejection rate
- human intervention rate
- mean iterations per spec
- generation lead time
- export-to-merge time

권장 대시보드:
- 계층별 오류율
- 승인 게이트 통과율
- 템플릿별 재작업률

---

## 13) 구현 로드맵

### Phase 1 (MVP, 2~3주)
- 7계층 폼 입력 + 검증
- Markdown 생성기
- ZIP export

### Phase 2 (운영화)
- 승인 워크플로
- 버전 비교(diff)
- 정책 엔진 연동

### Phase 3 (고도화)
- Git PR 템플릿 자동 생성
- KPI 대시보드
- 이벤트 기반 자동 실행(CI/Issue 연계)

---

## 14) 예시: 생성될 문서 골격

```md
# 03-tool-resource-agent.md

## Role & Responsibility
도구 접근 정책에 따라 read/write/execute/external 요청을 중재한다.

## Input Schema
- allowed_read_tools: string[]
- allowed_write_tools: string[]
- allowed_execute_tools: string[]
- blocked_tools: string[]

## Decision Rules
1. read-only 단계에서는 write/execute 요청 거부
2. high risk 작업은 external tool 호출 전 승인 필요

## Output Contract (JSON)
{
  "tool_plan": [...],
  "policy_checks": [...],
  "requires_approval": true
}
```

---

## 15) 기술 스택 권장안

- Frontend: Next.js + TypeScript + React Hook Form + Zod
- Backend: FastAPI + Pydantic + Jinja2
- Queue: Celery + Redis
- DB: PostgreSQL
- Observability: OpenTelemetry + Prometheus + Grafana
- Policy: OPA(Rego) 또는 내부 룰 엔진

---

## 16) 결론

이 설계의 핵심은 **구조화 입력 → 정책 검증 → 계층별 문서 생성 → 승인 게이트 → 관측/개선 루프**입니다.

즉, “좋은 프롬프트”보다 **좋은 시스템 경계(권한, 상태, 검증, 감사)**를 먼저 만들면, 실제 운영에서 재현 가능하고 안전한 agentic coding 오케스트레이션을 구현할 수 있습니다.
