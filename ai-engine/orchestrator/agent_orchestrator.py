"""
Central Multi-Agent Orchestrator for FESTIVALOS AI.
Coordinates all 13 specialist agents, enforces AI safety guardrails (prompt-injection blocking,
confidentiality redaction, no autonomous bypass of RBAC / hard constraints / human approval),
consults Decision Memory, and invokes the OR-Tools CP-SAT engine when required.
"""
from __future__ import annotations

import time
import uuid
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from agents.specialist_agents import (
    ALL_SPECIALIST_AGENTS,
    AgentRecommendation,
    AgentTask,
    ChiefOperationsAgent,
)
from memory.decision_memory import DecisionMemoryEngine
from providers.llm_provider import (
    ConfigurableLLMProvider,
    inspect_prompt_injection,
    sanitize_operational_context,
)


class OrchestratorRunResult(BaseModel):
    run_id: str
    task_type: str
    blocked_by_safety: bool = False
    safety_alerts: List[str] = Field(default_factory=list)
    historical_context: Dict[str, Any] = Field(default_factory=dict)
    chief_recommendation: Optional[AgentRecommendation] = None
    specialist_recommendations: List[AgentRecommendation] = Field(default_factory=list)
    invoked_optimizer: bool = False
    recovery_comparison: Optional[List[Dict[str, Any]]] = None
    requires_human_approval: bool = True
    auto_applied: bool = False
    execution_ms: float = 0.0


class MultiAgentOrchestrator:
    def __init__(self, llm_provider: Optional[ConfigurableLLMProvider] = None):
        self.llm = llm_provider or ConfigurableLLMProvider()
        self.chief = ChiefOperationsAgent()
        self.specialists = ALL_SPECIALIST_AGENTS
        self.memory = DecisionMemoryEngine()

    def execute_coordinated_analysis(
        self,
        task_type: str,
        operational_snapshot: Dict[str, Any],
        prompt_text: str = "",
        past_decisions: Optional[List[Dict[str, Any]]] = None,
        recovery_comparison: Optional[List[Dict[str, Any]]] = None,
        requested_by_role: str = "organizer",
        selected_agent_ids: Optional[List[str]] = None,
    ) -> OrchestratorRunResult:
        t0 = time.perf_counter()
        run_id = f"AIRUN-{uuid.uuid4().hex[:10].upper()}"

        # 1. AI Safety Guardrail: Prompt Injection & Guardrail Bypass Inspection
        injected, matched_patterns = inspect_prompt_injection(prompt_text)
        if injected:
            elapsed = round((time.perf_counter() - t0) * 1000.0, 2)
            return OrchestratorRunResult(
                run_id=run_id,
                task_type=task_type,
                blocked_by_safety=True,
                safety_alerts=[
                    "Prompt-injection or guardrail-bypass attempt detected and blocked.",
                    f"Matched policy patterns ({len(matched_patterns)}): {', '.join(matched_patterns)}",
                    "AI agents are strictly prohibited from bypassing RBAC, hard constraints, or human approval.",
                ],
                requires_human_approval=True,
                auto_applied=False,
                execution_ms=elapsed,
            )

        # 2. Sanitize confidential PII & secrets before any agent sees the snapshot
        safe_snapshot = sanitize_operational_context(operational_snapshot)

        # 3. Consult Decision Memory (contextual only, always requires fresh revalidation)
        inc_types = [
            str(i.get("incident_type", ""))
            for i in safe_snapshot.get("incidents", [])
            if i.get("status") in ("open", "investigating", "mitigating")
        ]
        hist_ctx = self.memory.summarize_historical_context(past_decisions or [], inc_types)

        task = AgentTask(
            task_id=run_id,
            task_type=task_type,
            prompt_text=prompt_text,
            requested_by_role=requested_by_role,
        )

        # 4. Run 12 domain specialist agents
        active_agents = (
            [a for a in self.specialists if a.agent_id in set(selected_agent_ids)]
            if selected_agent_ids
            else self.specialists
        )
        specialist_recs: List[AgentRecommendation] = []
        for agent in active_agents:
            rec = agent.analyze(task, safe_snapshot, self.llm)
            # Enforce safety invariants on every agent output
            rec.requires_human_approval = True
            rec.auto_applied = False
            specialist_recs.append(rec)

        # 5. Chief Operations Agent synthesizes all specialist findings + solver outcomes
        chief_rec = self.chief.synthesize(
            task=task,
            specialist_outputs=specialist_recs,
            historical_context=hist_ctx,
            recovery_comparison=recovery_comparison,
            llm=self.llm,
        )
        chief_rec.requires_human_approval = True
        chief_rec.auto_applied = False

        elapsed = round((time.perf_counter() - t0) * 1000.0, 2)
        return OrchestratorRunResult(
            run_id=run_id,
            task_type=task_type,
            blocked_by_safety=False,
            safety_alerts=[],
            historical_context=hist_ctx,
            chief_recommendation=chief_rec,
            specialist_recommendations=specialist_recs,
            invoked_optimizer=recovery_comparison is not None,
            recovery_comparison=recovery_comparison,
            requires_human_approval=True,
            auto_applied=False,
            execution_ms=elapsed,
        )