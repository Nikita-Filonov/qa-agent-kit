import allure
import grpc

from assertions.base import assert_equal


@allure.step("Check gRPC error status and details")
def assert_grpc_error(error: grpc.RpcError, code: grpc.StatusCode, details: str) -> None:
    assert_equal(error.code(), code, "gRPC status")
    assert_equal(error.details(), details, "gRPC details")
