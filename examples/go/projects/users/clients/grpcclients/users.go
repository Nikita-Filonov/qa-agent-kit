package grpcclients

import (
	"context"

	v1 "github.com/Nikita-Filonov/api-go-autotests-server/gen/go/v1"

	"example.org/qa/examples/projects/users/transport"
)

type UsersClient struct {
	Service   v1.UsersServiceClient
	Transport transport.GRPC
}

func (c UsersClient) Create(
	ctx context.Context,
	request *v1.CreateUserRequest,
) (*v1.GetUserResponse, error) {
	ctx, cancel := c.Transport.Context(ctx)
	defer cancel()
	return c.Service.CreateUser(ctx, request)
}

func (c UsersClient) GetMe(ctx context.Context) (*v1.GetUserResponse, error) {
	ctx, cancel := c.Transport.Context(ctx)
	defer cancel()
	return c.Service.GetMe(ctx, &v1.Empty{})
}

func (c UsersClient) Delete(ctx context.Context, id string) (*v1.Empty, error) {
	ctx, cancel := c.Transport.Context(ctx)
	defer cancel()
	return c.Service.DeleteUser(ctx, &v1.GetUserRequest{Id: id})
}
