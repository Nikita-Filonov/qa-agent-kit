package assertions

import (
	"net/http"

	v1 "github.com/Nikita-Filonov/api-go-autotests-server/gen/go/v1"
	"github.com/Nikita-Filonov/axiom"
	"github.com/Nikita-Filonov/axiom/plugins/testallure"
	"github.com/stretchr/testify/require"

	"example.org/qa/examples/projects/users/clients/httpclients"
	"example.org/qa/examples/projects/users/models"
)

type Assertion struct {
	cfg   *axiom.Config
	check *require.Assertions
}

func New(cfg *axiom.Config) Assertion {
	return Assertion{cfg: cfg, check: require.New(testallure.T(cfg))}
}

func (a Assertion) step(name string, check func()) {
	a.cfg.Step(name, func() {
		a.cfg.Log(axiom.NewInfoLog(name))
		check()
	})
}

func (a Assertion) HTTPUpdateUserResponse(
	response httpclients.UpdateUserResponse,
	err error,
	expected models.User,
) {
	a.step("Check updated HTTP profile", func() {
		a.check.NoError(err)
		a.check.Equal(http.StatusOK, response.Status, response.Error.Detail)
		a.check.Equal(expected, response.Data.User, "updated user")
	})
}

func (a Assertion) HTTPEmptyNameError(response httpclients.UpdateUserResponse, err error) {
	a.step("Check empty-name validation", func() {
		a.check.NoError(err)
		a.check.Equal(http.StatusUnprocessableEntity, response.Status)
		a.check.Equal("name fields must contain 1 to 50 characters", response.Error.Detail)
	})
}

func (a Assertion) GRPCGetMeResponse(response *v1.GetUserResponse, err error, expected models.User) {
	a.step("Check persisted gRPC profile", func() {
		a.check.NoError(err)
		actual := response.GetUser()
		a.check.NotNil(actual, "missing GetMe profile")
		a.check.Equal(expected.ID, actual.Id, "user ID")
		a.check.Equal(expected.Email, actual.Email, "email")
		a.check.Equal(expected.FirstName, actual.FirstName, "first name")
		a.check.Equal(expected.LastName, actual.LastName, "last name")
		a.check.Equal(expected.MiddleName, actual.MiddleName, "middle name")
	})
}
