# Orchestration

7계층 Agentic Coding 오케스트레이션 설계 입력값을 받아 계층별 `agent.md` 문서를 자동 생성하는 반응형 웹앱입니다.

## Tech Stack
- Python 3.11
- Flask + Flask-SQLAlchemy
- PostgreSQL
- Docker Desktop + Docker Compose
- Bootstrap 5 (responsive UI)

## Run with Docker Compose
```bash
docker compose up --build
```

실행 후: `http://localhost:5000`

## App Features
- 7계층 입력 폼(Intake ~ Evaluation)
- 입력 검증 후 문서 자동 생성
- 생성 문서 8종 저장
  - `00-master-orchestration.md`
  - `01-intake-agent.md` ~ `07-evaluation-observability-agent.md`
- 생성 결과 DB 저장 + 파일 시스템(`app/generated/spec-{id}`) 저장
- 반응형 웹 UI

## Project Structure
- `app/app.py`: Flask 엔트리포인트/라우팅
- `app/models.py`: PostgreSQL 모델
- `app/generator.py`: 계층별 Markdown 생성기
- `app/templates/*`: UI 템플릿
- `docker-compose.yml`: 웹/DB 구성
- `Dockerfile`: 웹 컨테이너 빌드

## Design Document
- `DESIGN_SPEC.md`: 전체 7계층 오케스트레이션 설계서
