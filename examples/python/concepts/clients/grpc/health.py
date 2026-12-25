from grpc_health.v1.health_pb2 import HealthCheckRequest, HealthCheckResponse
from grpc_health.v1.health_pb2_grpc import HealthStub


class HealthClient:
    def __init__(self, stub: HealthStub, timeout: float) -> None:
        self.stub = stub
        self.timeout = timeout

    def check_api(self, service: str) -> HealthCheckResponse:
        request = HealthCheckRequest(service=service)
        return self.stub.Check(request, timeout=self.timeout)
