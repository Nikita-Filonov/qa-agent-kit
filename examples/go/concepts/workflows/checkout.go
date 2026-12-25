package workflows

import (
	"context"
	"fmt"
)

type Cart struct {
	ID string
}

type Order struct {
	ID     string
	CartID string
}

type ShopClient interface {
	CreateCart(ctx context.Context, sku string) (Cart, error)
	Submit(ctx context.Context, cartID string) (Order, error)
}

type Checkout struct {
	Client ShopClient
}

func (c Checkout) Buy(ctx context.Context, sku string) (Order, error) {
	cart, err := c.Client.CreateCart(ctx, sku)
	if err != nil {
		return Order{}, fmt.Errorf("create cart for %s: %w", sku, err)
	}

	order, err := c.Client.Submit(ctx, cart.ID)
	if err != nil {
		return Order{}, fmt.Errorf("submit cart %s: %w", cart.ID, err)
	}
	return order, nil
}
