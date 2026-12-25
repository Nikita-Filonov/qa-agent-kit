package workflows

import (
	"context"
	"testing"

	"github.com/stretchr/testify/require"
)

type shop struct {
	createErr error
	submitted []string
}

func (s *shop) CreateCart(context.Context, string) (Cart, error) {
	if s.createErr != nil {
		return Cart{}, s.createErr
	}
	return Cart{ID: "cart-7"}, nil
}

func (s *shop) Submit(_ context.Context, id string) (Order, error) {
	s.submitted = append(s.submitted, id)
	return Order{ID: "order-1", CartID: id}, nil
}

func TestCheckoutUsesTheNewCart(t *testing.T) {
	client := &shop{}
	checkout := Checkout{Client: client}

	order, err := checkout.Buy(t.Context(), "TEA")

	require.NoError(t, err)
	require.Equal(t, Order{ID: "order-1", CartID: "cart-7"}, order)
	require.Equal(t, []string{"cart-7"}, client.submitted)
}

func TestFailedCartStopsCheckout(t *testing.T) {
	client := &shop{createErr: context.DeadlineExceeded}
	checkout := Checkout{Client: client}

	_, err := checkout.Buy(t.Context(), "TEA")

	require.ErrorIs(t, err, context.DeadlineExceeded)
	require.Empty(t, client.submitted)
}
