package fixtures

import (
	v1 "github.com/Nikita-Filonov/api-go-autotests-server/gen/go/v1"
	"github.com/Nikita-Filonov/axiom"

	"example.org/qa/examples/projects/users/clients/grpcclients"
	"example.org/qa/examples/projects/users/clients/httpclients"
	"example.org/qa/examples/projects/users/resources"
	"example.org/qa/examples/projects/users/transport"
)

func usersClient(cfg *axiom.Config, token string) grpcclients.UsersClient {
	return grpcclients.UsersClient{
		Service:   v1.NewUsersServiceClient(resources.GRPC.Get(cfg.Runner)),
		Transport: transport.GRPC{Timeout: resources.Config.Get(cfg.Runner).Timeout, Token: token},
	}
}

func authenticationClient(cfg *axiom.Config) grpcclients.AuthenticationClient {
	return grpcclients.AuthenticationClient{
		Service:   v1.NewAuthenticationServiceClient(resources.GRPC.Get(cfg.Runner)),
		Transport: transport.GRPC{Timeout: resources.Config.Get(cfg.Runner).Timeout},
	}
}

var PrivateGRPCUsers = axiom.DefineFixture("users.grpc", newPrivateGRPCUsers)
var PrivateHTTPUsers = axiom.DefineFixture("users.http", newPrivateHTTPUsers)

func newPrivateGRPCUsers(cfg *axiom.Config) (grpcclients.UsersClient, func(), error) {
	return usersClient(cfg, AccessToken.Get(cfg)), nil, nil
}

func newPrivateHTTPUsers(cfg *axiom.Config) (httpclients.UsersClient, func(), error) {
	client := transport.HTTP{
		Client:  resources.HTTP.Get(cfg.Runner),
		BaseURL: resources.Config.Get(cfg.Runner).HTTPURL,
		Token:   AccessToken.Get(cfg),
	}
	return httpclients.UsersClient{Transport: client}, nil, nil
}
