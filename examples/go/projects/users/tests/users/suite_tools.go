package users

import (
	"github.com/Nikita-Filonov/axiom"

	"example.org/qa/examples/projects/users/assertions"
	"example.org/qa/examples/projects/users/builders"
	"example.org/qa/examples/projects/users/clients/grpcclients"
	"example.org/qa/examples/projects/users/clients/httpclients"
	"example.org/qa/examples/projects/users/fixtures"
	"example.org/qa/examples/projects/users/models"
)

type suiteTools struct {
	cfg *axiom.Config

	Builder builders.Builder
	Assert  assertions.Assertion
}

var suiteToolset = axiom.NewToolset("users.tools", newSuiteTools)

func newSuiteTools(cfg *axiom.Config) suiteTools {
	return suiteTools{cfg: cfg, Builder: builders.Builder{}, Assert: assertions.New(cfg)}
}

func (t suiteTools) User() models.User {
	return fixtures.Account.Get(t.cfg).User
}

func (t suiteTools) HTTPUsers() httpclients.UsersClient {
	return fixtures.PrivateHTTPUsers.Get(t.cfg)
}

func (t suiteTools) GRPCUsers() grpcclients.UsersClient {
	return fixtures.PrivateGRPCUsers.Get(t.cfg)
}
