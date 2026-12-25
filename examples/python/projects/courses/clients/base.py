import grpc

from config import settings
from tools.logger import get_logger

logger = get_logger(__name__)


class RPCLogger(grpc.UnaryUnaryClientInterceptor):
    def intercept_unary_unary(self, continuation, client_call_details, request):
        response = continuation(client_call_details, request)
        logger.info("%s -> %s", client_call_details.method, response.code().name)
        return response


def build_grpc_channel() -> grpc.Channel:
    channel = grpc.insecure_channel(settings.grpc_address)
    return grpc.intercept_channel(channel, RPCLogger())
