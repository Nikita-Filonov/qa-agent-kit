package grpcclients

import (
	"context"

	v1 "github.com/Nikita-Filonov/api-go-autotests-server/gen/go/v1"

	"example.org/qa/examples/projects/users/transport"
)

type AuthenticationClient struct {
	Service   v1.AuthenticationServiceClient
	Transport transport.GRPC
}

func (c AuthenticationClient) Login(
	ctx context.Context,
	request *v1.LoginRequest,
) (*v1.LoginResponse, error) {
	ctx, cancel := c.Transport.Context(ctx)
	defer cancel()
	return c.Service.Login(ctx, request)
}
