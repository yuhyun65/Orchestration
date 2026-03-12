from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class SpecPayload:
    project_name: str
    repo: str
    branch: str
    intake_goal: str
    intake_constraints: str
    intake_success: str
    planner_categories: str
    planner_breakdown: str
    tools_read: str
    tools_write: str
    tools_execute: str
    runtime_environment: str
    runtime_limits: str
    memory_policy: str
    governance_policy: str
    evaluation_kpis: str
    evaluation_cycle: str


LAYER_TEMPLATES = {
    "01-intake-agent.md": """# Intake Agent\n\n## Role\n사용자 요청을 구조화된 Task Spec으로 변환합니다.\n\n## Inputs\n- Goal: {intake_goal}\n- Constraints: {intake_constraints}\n- Success Criteria: {intake_success}\n\n## Outputs\n- task_id\n- risk_level\n- required_approvals\n- deadline/budget\n\n## Guardrails\n- 자연어를 바로 실행하지 않습니다.\n- 구조화 명세(JSON) 생성 후 다음 단계로 전달합니다.\n""",
    "02-router-planner-agent.md": """# Router / Planner Agent\n\n## Role\n작업을 분류하고 실행 계획으로 분해합니다.\n\n## Classification\n{planner_categories}\n\n## Task Breakdown\n{planner_breakdown}\n\n## Required Plan Sections\n- 수정 범위\n- 읽어야 할 파일\n- 영향 범위\n- 검증 명령어\n- 롤백 방법\n- 승인 필요 여부\n""",
    "03-tool-resource-agent.md": """# Tool / Resource Agent\n\n## Role\n읽기/쓰기/실행 도구를 정책 기반으로 중재합니다.\n\n## Allowed Read Tools\n{tools_read}\n\n## Allowed Write Tools\n{tools_write}\n\n## Allowed Execute Tools\n{tools_execute}\n\n## Policy\n- read/write/execute 권한을 분리 운영\n- 고위험 단계는 승인 게이트 요구\n""",
    "04-execution-runtime-agent.md": """# Execution Runtime Agent\n\n## Role\n격리된 실행 환경에서 안전하게 작업을 수행합니다.\n\n## Runtime Environment\n{runtime_environment}\n\n## Runtime Limits\n{runtime_limits}\n\n## Required Controls\n- workspace isolation\n- timeout\n- resource limits\n- secret masking\n- execution logs\n""",
    "05-memory-state-agent.md": """# Memory / State Agent\n\n## Role\n작업 상태와 근거를 계층화하여 저장/압축합니다.\n\n## State Policy\n{memory_policy}\n\n## Required Memory Layers\n- Working memory\n- Task memory\n- Project memory\n\n## Compaction Rule\n핵심 결정과 증거 중심으로 요약하고 히스토리를 버전 관리합니다.\n""",
    "06-governance-safety-agent.md": """# Governance / Safety Agent\n\n## Role\n권한 정책과 승인 게이트를 강제합니다.\n\n## Governance Policy\n{governance_policy}\n\n## Mandatory Gates\n- low risk: 테스트 통과 시 자동 PR\n- medium risk: 리뷰 승인 후 PR\n- high risk: 설계/보안 검토 후 진행\n""",
    "07-evaluation-observability-agent.md": """# Evaluation / Observability Agent\n\n## Role\n운영 KPI를 수집하고 지속 개선 루프를 유지합니다.\n\n## KPI\n{evaluation_kpis}\n\n## Review Cycle\n{evaluation_cycle}\n\n## Essential Metrics\n- task success rate\n- first-pass success rate\n- patch rejection rate\n- rollback rate\n- time-to-merge\n""",
    "00-master-orchestration.md": """# Master Orchestration\n\n## Project\n- Name: {project_name}\n- Repo: {repo}\n- Branch: {branch}\n\n## End-to-End Flow\n1. Intake\n2. Explore\n3. Plan\n4. Approval Gate 1\n5. Implement\n6. Validate\n7. Review\n8. Approval Gate 2\n9. Close\n\n## Layer Contracts\n- Intake: structured task spec\n- Planner: bounded execution plan\n- Tooling: principle-of-least-privilege\n- Runtime: isolated execution\n- Memory: evidence-based state\n- Governance: policy + human oversight\n- Evaluation: KPI-driven improvement\n""",
}


def generate_documents(payload: SpecPayload) -> Dict[str, str]:
    as_dict = payload.__dict__
    docs = {}
    for filename, template in LAYER_TEMPLATES.items():
        docs[filename] = template.format(**as_dict).strip() + "\n"
    return docs
