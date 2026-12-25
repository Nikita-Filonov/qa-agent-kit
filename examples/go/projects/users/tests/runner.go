package tests

import (
	"github.com/Nikita-Filonov/axiom"
	"github.com/Nikita-Filonov/axiom/plugins/testallure"
	"github.com/Nikita-Filonov/axiom/plugins/testlogger"

	"example.org/qa/examples/projects/users/resources"
)

var Runner = axiom.NewRunner(
	axiom.WithRunnerMeta(axiom.WithMetaTags("api", "regression"), axiom.WithMetaEpic("Profiles")),
	axiom.WithRunnerPlugins(testallure.Plugin(), testlogger.Plugin()),
	axiom.WithRunnerResources(resources.Config, resources.GRPC, resources.HTTP),
)
