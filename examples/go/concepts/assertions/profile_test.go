package assertions

import (
	"net/http"
	"testing"

	"github.com/Nikita-Filonov/axiom"

	"example.org/qa/examples/projects/users/clients/httpclients"
	"example.org/qa/examples/projects/users/models"
)

func TestUpdatedProfile(t *testing.T) {
	runner := axiom.NewRunner()
	testCase := axiom.NewCase(axiom.WithCaseName("Renaming keeps the original user ID"))
	runner.RunCase(t, testCase, func(cfg *axiom.Config) {
		expected := models.User{ID: "42", FirstName: "Grace"}
		response := httpclients.UpdateUserResponse{
			Status: http.StatusOK,
			Data:   models.UserResponse{User: models.User{ID: "42", FirstName: "Grace"}},
		}

		New(cfg).UpdateResponse(response, nil, expected)
	})
}
