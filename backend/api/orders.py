from square import Square
from square.environment import SquareEnvironment
from square.core.api_error import ApiError
from dotenv import load_dotenv
import os
import uuid

load_dotenv()

client = Square(
    environment=SquareEnvironment.SANDBOX,
    token=os.getenv("ACCESS_TOKEN")
)


def create_order(
    location_id: str,
    line_items: list,
    customer_id: str = None,
    reference_id: str = None,
    fulfillment: dict = None,
    taxes: list = None,
    discounts: list = None,
    state: str = "OPEN",
    idempotency_key: str = None
):
    """
    Creates a new order in the Square sandbox.

    Args:
        location_id: The ID of the location for this order (required)
        line_items: List of line item dicts. Each can be:
            Catalog-based:
                - catalog_object_id: ID of the catalog item variation
                - quantity: Quantity as string (e.g., "1")
                - modifiers: Optional list of modifier dicts
            Ad hoc:
                - name: Item name
                - quantity: Quantity as string (e.g., "1")
                - base_price_money: Dict with amount (cents) and currency
                - modifiers: Optional list of modifier dicts
        customer_id: Optional customer ID to associate with order
        reference_id: Optional reference ID for external systems
        fulfillment: Optional fulfillment dict with:
            - type: "PICKUP", "SHIPMENT", or "DELIVERY"
            - state: "PROPOSED", "RESERVED", "PREPARED", "COMPLETED", "CANCELED", "FAILED"
            - pickup_details/shipment_details/delivery_details: Type-specific details
        taxes: Optional list of tax dicts with:
            - catalog_object_id: ID of catalog tax, OR
            - name, percentage: For ad hoc taxes
            - scope: "ORDER" or "LINE_ITEM"
        discounts: Optional list of discount dicts
        state: Order state - "OPEN" (default) or "DRAFT"
        idempotency_key: Unique key for idempotency (auto-generated if not provided)

    Returns:
        The created order object

    Raises:
        ApiError: If the Square API returns an error
        ValueError: If required fields are missing
    """
    if not location_id:
        raise ValueError("location_id is required")
    if not line_items:
        raise ValueError("At least one line item is required")

    if idempotency_key is None:
        idempotency_key = str(uuid.uuid4())

    order_data = {
        "location_id": location_id,
        "line_items": line_items,
        "state": state
    }

    if customer_id:
        order_data["customer_id"] = customer_id
    if reference_id:
        order_data["reference_id"] = reference_id
    if taxes:
        order_data["taxes"] = taxes
    if discounts:
        order_data["discounts"] = discounts
    if fulfillment:
        order_data["fulfillments"] = [fulfillment]

    try:
        response = client.orders.create(
            idempotency_key=idempotency_key,
            order=order_data
        )
        print(f"Order created successfully: {response.order.id}")
        return response.order
    except ApiError as e:
        raise ApiError(f"Error creating order: {e}")


def create_catalog_line_item(
    catalog_object_id: str,
    quantity: str = "1",
    modifiers: list = None
):
    """
    Helper to create a catalog-based line item dict.

    Args:
        catalog_object_id: ID of the catalog item variation
        quantity: Quantity as string (default "1")
        modifiers: Optional list of modifier dicts with catalog_object_id and quantity

    Returns:
        Line item dict ready for create_order
    """
    line_item = {
        "catalog_object_id": catalog_object_id,
        "quantity": quantity
    }
    if modifiers:
        line_item["modifiers"] = modifiers
    return line_item


def create_adhoc_line_item(
    name: str,
    quantity: str,
    price_cents: int,
    currency: str = "USD",
    modifiers: list = None
):
    """
    Helper to create an ad hoc line item dict.

    Args:
        name: Item name
        quantity: Quantity as string (e.g., "1", "0.50")
        price_cents: Price in cents (e.g., 1200 for $12.00)
        currency: Currency code (default "USD")
        modifiers: Optional list of ad hoc modifier dicts

    Returns:
        Line item dict ready for create_order
    """
    line_item = {
        "name": name,
        "quantity": quantity,
        "base_price_money": {
            "amount": price_cents,
            "currency": currency
        }
    }
    if modifiers:
        line_item["modifiers"] = modifiers
    return line_item


def create_pickup_fulfillment(
    recipient_name: str,
    pickup_at: str = None,
    note: str = None,
    state: str = "PROPOSED"
):
    """
    Helper to create a pickup fulfillment dict.

    Args:
        recipient_name: Display name of the recipient
        pickup_at: Pickup time in RFC 3339 format (e.g., "2024-01-15T14:30:00Z")
        note: Optional note for the order
        state: Fulfillment state (default "PROPOSED")

    Returns:
        Fulfillment dict ready for create_order
    """
    pickup_details = {
        "recipient": {
            "display_name": recipient_name
        }
    }
    if pickup_at:
        pickup_details["pickup_at"] = pickup_at
        pickup_details["schedule_type"] = "SCHEDULED"
    if note:
        pickup_details["note"] = note

    return {
        "type": "PICKUP",
        "state": state,
        "pickup_details": pickup_details
    }


def create_shipment_fulfillment(
    recipient_name: str,
    address: dict,
    expected_shipped_at: str = None,
    state: str = "PROPOSED"
):
    """
    Helper to create a shipment fulfillment dict.

    Args:
        recipient_name: Display name of the recipient
        address: Shipping address dict with address_line_1, locality, etc.
        expected_shipped_at: Expected ship date in RFC 3339 format
        state: Fulfillment state (default "PROPOSED")

    Returns:
        Fulfillment dict ready for create_order
    """
    shipment_details = {
        "recipient": {
            "display_name": recipient_name,
            "address": address
        }
    }
    if expected_shipped_at:
        shipment_details["expected_shipped_at"] = expected_shipped_at

    return {
        "type": "SHIPMENT",
        "state": state,
        "shipment_details": shipment_details
    }


def calculate_order(
    location_id: str,
    line_items: list,
    taxes: list = None,
    discounts: list = None
):
    """
    Calculate order totals without creating an order.

    Args:
        location_id: The ID of the location
        line_items: List of line item dicts
        taxes: Optional list of tax dicts
        discounts: Optional list of discount dicts

    Returns:
        The calculated order with totals
    """
    order_data = {
        "location_id": location_id,
        "line_items": line_items
    }
    if taxes:
        order_data["taxes"] = taxes
    if discounts:
        order_data["discounts"] = discounts

    try:
        response = client.orders.calculate(order=order_data)
        print(f"Order calculated - Total: {response.order.total_money}")
        return response.order
    except ApiError as e:
        raise ApiError(f"Error calculating order: {e}")
