import time
from dataclasses import dataclass

from opentelemetry import metrics


meter = metrics.get_meter(__name__)
circuit_state_metric = meter.create_up_down_counter(
    "llm_circuit_state",
    description="Estado del circuit breaker (1=abierto, 0=cerrado)",
)

@dataclass
class CircuitBreakerState:
    state: str = "closed"
    failure_count: int = 0
    last_failure_time: float | None = None


class CircuitBreaker:
    def __init__(self, failure_threshold: int, recovery_timeout: float):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = CircuitBreakerState()

    def allow_request(self) -> bool:
        if self.state.state == "closed":
            return True

        if self.state.state == "open":
            elapsed = time.perf_counter() - (self.state.last_failure_time or 0)
            if elapsed >= self.recovery_timeout:
                self.state.state = "half-open"
                return True
            return False

        # half-open
        return True

    def record_success(self):
        self.state.state = "closed"
        self.state.failure_count = 0
        self.state.last_failure_time = None
        circuit_state_metric.add(-1)

    def record_failure(self):
        self.state.failure_count += 1
        self.state.last_failure_time = time.perf_counter()

        if self.state.failure_count >= self.failure_threshold:
            self.state.state = "open"
            circuit_state_metric.add(1)
