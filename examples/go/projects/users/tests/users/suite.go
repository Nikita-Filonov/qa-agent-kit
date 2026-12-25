package users

import (
	"github.com/Nikita-Filonov/axiom"

	"example.org/qa/examples/projects/users/fixtures"
	"example.org/qa/examples/projects/users/tests"
)

type suite struct{ axiom.Suite }

var runner = tests.Runner.Join(axiom.NewRunner(
	axiom.WithRunnerMeta(axiom.WithMetaFeature("Users"), axiom.WithMetaSuite("HTTP and gRPC")),
	axiom.WithRunnerFixtures(
		fixtures.Account,
		fixtures.AccessToken,
		fixtures.PrivateHTTPUsers,
		fixtures.PrivateGRPCUsers,
	),
	axiom.WithRunnerHooks(axiom.WithBeforeTest(suiteToolset.Bind)),
))
