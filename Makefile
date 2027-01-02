.PHONY: test demo agent-demo coercion underwriter publish stress clean

test:
	python tests/test_core.py
	python tests/test_stress.py
	python tests/test_lease_gate.py

demo:
	python examples/run_oracle.py --demo nordic --underwriter

agent-demo:
	python examples/agent_lease_demo.py

coercion:
	python examples/run_oracle.py --demo coercion --underwriter

underwriter:
	python examples/underwriter_demo.py

publish:
	python telemetry/publish_node.py --node-id local-dev

stress:
	python examples/stress_demo.py

clean:
	rm -f telemetry/tuples.jsonl
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
