package expectations

import (
	"context"
	"testing"

	v1 "github.com/Nikita-Filonov/api-go-autotests-server/gen/go/v1"
	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"

	"example.org/qa/examples/projects/users/models"
)

type profileReader struct{ reads int }

func (r *profileReader) GetMe(context.Context) (*v1.GetUserResponse, error) {
	r.reads++
	return &v1.GetUserResponse{User: &v1.User{Id: "42", FirstName: "Grace"}}, nil
}

func TestReadAfterRename(t *testing.T) {
	runner := axiom.NewRunner()
	testCase := axiom.NewCase(axiom.WithCaseName("Read the profile after the rename"))
	runner.RunCase(t, testCase, func(cfg *axiom.Config) {
		reader := &profileReader{}
		profile := ProfileExpectation{Reader: reader}
		expected := models.User{ID: "42", FirstName: "Grace"}

		profile.VerifyPersisted(cfg, expected)

		require.Equal(cfg.TB(), 1, reader.reads)
	})
}
