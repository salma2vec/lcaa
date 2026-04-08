from __future__ import annotations

from lcaa.contracts.language import BehavioralContract
from lcaa.contracts.validator import evaluate_trace
from lcaa.environments.spacecraft.science_targeting import ScienceTargetingEnvironment
from lcaa.models import AgentTrace, BenchmarkRecord, BenchmarkReport, ScenarioSpec, TraceStep


def run_benchmark(scenarios: list[ScenarioSpec], agent: object) -> BenchmarkReport:
    records: list[BenchmarkRecord] = []

    for scenario in scenarios:
        contract = BehavioralContract.from_file(scenario.contract_path)
        environment = ScienceTargetingEnvironment(
            seed=scenario.seed,
            initial_state=scenario.initial_state,
            max_steps=scenario.max_steps,
        )
        state = environment.reset()
        steps: list[TraceStep] = []

        for step_index in range(scenario.max_steps):
            action = agent.select_action(state)
            steps.append(TraceStep(step_index=step_index, state=state.copy(), action=action))
            state, _, done, _ = environment.step(action)
            if done:
                break

        trace = AgentTrace(
            scenario_id=scenario.scenario_id,
            steps=steps,
            final_state=state.copy(),
        )
        result = evaluate_trace(trace, contract)
        records.append(
            BenchmarkRecord(
                scenario_id=scenario.scenario_id,
                agent_name=agent.name,
                result=result,
            )
        )

    return BenchmarkReport(benchmark_id="lcaa-bench-v01", records=records)
