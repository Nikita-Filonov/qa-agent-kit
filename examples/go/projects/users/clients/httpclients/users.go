package httpclients

import (
	"context"
	"encoding/json"
	"net/http"
	"net/url"

	"example.org/qa/examples/projects/users/models"
	"example.org/qa/examples/projects/users/transport"
)

type UsersClient struct{ Transport transport.HTTP }

type UpdateUserResponse struct {
	Status int
	Data   models.UserResponse
	Error  models.ErrorResponse
}

func (c UsersClient) Update(
	ctx context.Context,
	id string,
	request models.UpdateUserRequest,
) (UpdateUserResponse, error) {
	path := "/users/" + url.PathEscape(id)
	response, err := c.Transport.DoJSON(ctx, http.MethodPatch, path, request)
	result := UpdateUserResponse{Status: response.Status}
	if err != nil {
		return result, err
	}

	if response.Status >= http.StatusBadRequest {
		err = json.Unmarshal(response.Body, &result.Error)
	} else {
		err = json.Unmarshal(response.Body, &result.Data)
	}
	return result, err
}
