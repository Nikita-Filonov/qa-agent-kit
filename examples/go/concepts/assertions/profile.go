package assertions

import (
	"net/http"

	v1 "github.com/Nikita-Filonov/api-go-autotests-server/gen/go/v1"
	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"

	"example.org/qa/examples/projects/users/clients/httpclients"
	"example.org/qa/examples/projects/users/models"
)

type ProfileAssertions struct {
	cfg *axiom.Config
}

func New(cfg *axiom.Config) ProfileAssertions {
	return ProfileAssertions{cfg: cfg}
}

func (a ProfileAssertions) UpdateResponse(
	response httpclients.UpdateUserResponse,
	err error,
	expected models.User,
) {
	a.cfg.Step("Check the updated profile", func() {
		check := require.New(a.cfg.TB())
		check.NoError(err)
		check.Equal(http.StatusOK, response.Status, "update status")
		check.Equal(expected, response.Data.User, "updated profile")
	})
}

func (a ProfileAssertions) StoredProfile(response *v1.GetUserResponse, err error, expected models.User) {
	a.cfg.Step("Check profile identity and name", func() {
		check := require.New(a.cfg.TB())
		check.NoError(err)
		actual := response.GetUser()
		check.NotNil(actual, "missing profile")
		check.Equal(expected.ID, actual.GetId(), "user ID")
		check.Equal(expected.FirstName, actual.GetFirstName(), "first name")
	})
}
