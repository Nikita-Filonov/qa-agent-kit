package expectations

import (
	"context"

	v1 "github.com/Nikita-Filonov/api-go-autotests-server/gen/go/v1"
	"github.com/Nikita-Filonov/axiom"

	"example.org/qa/examples/concepts/assertions"
	"example.org/qa/examples/projects/users/models"
)

type ProfileReader interface {
	GetMe(ctx context.Context) (*v1.GetUserResponse, error)
}

type ProfileExpectation struct {
	Reader ProfileReader
}

func (e ProfileExpectation) VerifyPersisted(cfg *axiom.Config, expected models.User) {
	cfg.Step("Read the persisted profile over gRPC", func() {
		response, err := e.Reader.GetMe(cfg.Context.RPC)

		assertions.New(cfg).StoredProfile(response, err, expected)
	})
}
