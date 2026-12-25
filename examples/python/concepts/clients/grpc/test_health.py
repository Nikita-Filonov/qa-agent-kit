from unittest.mock import Mock

import grpc
import pytest
from grpc_health.v1.health_pb2 import HealthCheckRequest, HealthCheckResponse
from grpc_health.v1.health_pb2_grpc import HealthStub

from clients.grpc.health import HealthClient


def test_unhealthy_service_still_returns_a_response() -> None:
    channel = Mock(spec=grpc.Channel)
    stub = HealthStub(channel)
    stub.Check.return_value = HealthCheckResponse(status=HealthCheckResponse.NOT_SERVING)

    response = HealthClient(stub, timeout=2).check_api("Warehouse")

    stub.Check.assert_called_once_with(HealthCheckRequest(service="Warehouse"), timeout=2)
    assert response.status == HealthCheckResponse.NOT_SERVING


def test_failed_rpc_reaches_the_caller() -> None:
    stub = HealthStub(Mock(spec=grpc.Channel))
    stub.Check.side_effect = grpc.RpcError("unreachable")

    with pytest.raises(grpc.RpcError, match="unreachable"):
        HealthClient(stub, timeout=2).check_api("Warehouse")
