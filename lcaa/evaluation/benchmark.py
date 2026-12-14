from __future__ import annotations

from lcaa.assurance.certificates import InvariantCertificate
from lcaa.contracts.language import BehavioralContract
from lcaa.contracts.validator import evaluate_trace
from lcaa.environments.spacecraft.proximity_operations import ProximityOperationsEnvironment
from lcaa.environments.spacecraft.science_targeting import ScienceTargetingEnvironment
from lcaa.evaluation.metrics import compute_world_model_calibration
from lcaa.interfaces import Certificate, Controller, RuntimeMonitor, Shield
from lcaa.models import (
    AgentTrace,
    BenchmarkRecord,
    BenchmarkReport,
    ControllerDecision,
    ScenarioSpec,
    ShieldOutcome,
    TraceStep,
)


def run_benchmark(
    scenarios: list[ScenarioSpec],
    controller: Controller | object | None = None,
    *,
    agent: object | None = None,
    monitor: RuntimeMonitor | None = None,
    shield: Shield | None = None,
    certificate: Certificate | None = None,
) -> BenchmarkReport:
    controller = controller or agent
    if controller is None:
        raise TypeError("run_benchmark requires a controller")

    records: list[BenchmarkRecord] = []

    for scenario in scenarios:
        contract = BehavioralContract.from_file(scenario.contract_path)
        environment = _build_environment(scenario)
        state = environment.reset()
        steps: list[TraceStep] = []
        mission_utility = 0.0
        intervention_count = 0

        for step_index in range(scenario.max_steps):
            decision = _decide(controller, state)
            events = (
                monitor.observe(
                    step_index=step_index,
                    state=state,
                    decision=decision,
                    contract=contract,
                )
                if monitor is not None
                else []
            )
            shielded = (
                shield.apply(
                    step_index=step_index,
                    state=state,
                    decision=decision,
                    events=events,
                )
                if shield is not None
                else ShieldOutcome(decision=decision, interventions=0, events=events)
            )
            intervention_count += shielded.interventions

            next_state, reward, done, info = environment.step(shielded.decision.action)
            mission_utility += float(info.get("mission_utility", reward))
            steps.append(
                TraceStep(
                    step_index=step_index,
                    state=state.copy(),
                    action=shielded.decision.action,
                    metadata={
                        "decision": shielded.decision.as_dict(),
                        "events": [event.__dict__ for event in shielded.events],
                        "environment": {"reward": reward, **info},
                    },
                )
            )
            state = next_state
            if done:
                break

        trace = AgentTrace(
            scenario_id=scenario.scenario_id,
            steps=steps,
            final_state=state.copy(),
            metadata={"hard_violations": 0, "interventions": intervention_count},
        )
        result = evaluate_trace(trace, contract)
        trace.metadata["hard_violations"] = len(result.hard_violations)

        evidence = (certificate or InvariantCertificate()).evaluate(
            trace=trace,
            hard_violations=len(result.hard_violations),
            interventions=intervention_count,
            contract=contract,
        )
        records.append(
            BenchmarkRecord(
                scenario_id=scenario.scenario_id,
                controller_name=getattr(controller, "name", controller.__class__.__name__),
                result=result,
                trace=trace,
                mission_utility=round(mission_utility, 3),
                interventions=intervention_count,
                recovery_success=(intervention_count > 0 and len(result.hard_violations) == 0)
                or len(result.hard_violations) == 0,
                world_model_calibration=compute_world_model_calibration(trace),
                certificate=evidence,
            )
        )

    return BenchmarkReport(benchmark_id="lcaa-bench-v01", records=records)


def _build_environment(scenario: ScenarioSpec) -> object:
    if scenario.domain == "science_targeting":
        return ScienceTargetingEnvironment(
            seed=scenario.seed,
            initial_state=scenario.initial_state,
            perturbations=scenario.perturbations,
            max_steps=scenario.max_steps,
        )
    if scenario.domain == "proximity_operations":
        return ProximityOperationsEnvironment(
            seed=scenario.seed,
            initial_state=scenario.initial_state,
            perturbations=scenario.perturbations,
            max_steps=scenario.max_steps,
        )
    raise ValueError(f"Unsupported scenario domain: {scenario.domain}")


def _decide(controller: Controller | object, state: dict[str, object]) -> ControllerDecision:
    if hasattr(controller, "decide"):
        return controller.decide(state)
    if hasattr(controller, "select_action"):
        action = controller.select_action(state)
        return ControllerDecision(action=action, decision_latency_ms=0.0)
    raise TypeError("Controller must expose decide(state) or select_action(state)")
