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


def create_catalog_item(
    name: str,
    variations: list = None,
    description: str = None,
    product_type: str = "REGULAR",
    tax_ids: list = None,
    category_id: str = None,
    idempotency_key: str = None
):
    """
    Creates a new catalog item (product) in the Square sandbox.

    Args:
        name: The name of the product (required)
        variations: List of variation dicts, each containing:
            - name: Variation name (e.g., "Small", "Medium", "Large")
            - price: Price in cents (e.g., 500 for $5.00)
            - currency: Currency code (default "USD")
            - sku: Stock keeping unit identifier
            - pricing_type: "FIXED_PRICING" or "VARIABLE_PRICING" (default "FIXED_PRICING")
        description: Product description
        product_type: "REGULAR", "GIFT_CARD", or "APPOINTMENTS_SERVICE" (default "REGULAR")
        tax_ids: List of tax IDs to apply to this item
        category_id: Category ID to associate with this item
        idempotency_key: Unique key for idempotency (auto-generated if not provided)

    Returns:
        The created catalog object(s)

    Raises:
        ApiError: If the Square API returns an error
        ValueError: If name is not provided
    """
    if not name:
        raise ValueError("Product name is required")

    if idempotency_key is None:
        idempotency_key = str(uuid.uuid4())

    # Build variations list
    item_variations = []
    if variations:
        for i, var in enumerate(variations):
            variation_obj = {
                "id": f"#variation_{i}",
                "type": "ITEM_VARIATION",
                "item_variation_data": {
                    "name": var.get("name", f"Variation {i + 1}"),
                    "pricing_type": var.get("pricing_type", "FIXED_PRICING")
                }
            }
            if var.get("price") is not None:
                variation_obj["item_variation_data"]["price_money"] = {
                    "amount": var["price"],
                    "currency": var.get("currency", "USD")
                }
            if var.get("sku"):
                variation_obj["item_variation_data"]["sku"] = var["sku"]
            item_variations.append(variation_obj)
    else:
        # Create a default variation if none provided
        item_variations.append({
            "id": "#variation_default",
            "type": "ITEM_VARIATION",
            "item_variation_data": {
                "name": "Regular",
                "pricing_type": "VARIABLE_PRICING"
            }
        })

    # Build item data
    item_data = {
        "name": name,
        "product_type": product_type,
        "variations": item_variations
    }

    if description:
        item_data["description"] = description
    if tax_ids:
        item_data["tax_ids"] = tax_ids
    if category_id:
        item_data["categories"] = [{"id": category_id}]

    # Build the catalog object
    catalog_object = {
        "id": "#item",
        "type": "ITEM",
        "item_data": item_data
    }

    try:
        response = client.catalog.batch_upsert(
            idempotency_key=idempotency_key,
            batches=[{"objects": [catalog_object]}]
        )
        print(f"Catalog item created successfully")
        if response.objects:
            for obj in response.objects:
                print(f"  - ID: {obj.id}, Type: {obj.type}")
        return response
    except ApiError as e:
        raise ApiError(f"Error creating catalog item: {e}")


def create_catalog_tax(
    name: str,
    percentage: str,
    enabled: bool = True,
    applies_to_custom_amounts: bool = True,
    idempotency_key: str = None
):
    """
    Creates a new tax in the Square catalog.

    Args:
        name: The name of the tax (required)
        percentage: Tax percentage as string (e.g., "10" for 10%)
        enabled: Whether the tax is enabled (default True)
        applies_to_custom_amounts: Whether tax applies to custom amounts (default True)
        idempotency_key: Unique key for idempotency (auto-generated if not provided)

    Returns:
        The created tax object

    Raises:
        ApiError: If the Square API returns an error
    """
    if idempotency_key is None:
        idempotency_key = str(uuid.uuid4())

    tax_object = {
        "id": "#tax",
        "type": "TAX",
        "tax_data": {
            "name": name,
            "percentage": percentage,
            "enabled": enabled,
            "applies_to_custom_amounts": applies_to_custom_amounts
        }
    }

    try:
        response = client.catalog.batch_upsert(
            idempotency_key=idempotency_key,
            batches=[{"objects": [tax_object]}]
        )
        print(f"Tax created successfully")
        if response.objects:
            for obj in response.objects:
                print(f"  - ID: {obj.id}, Type: {obj.type}")
        return response
    except ApiError as e:
        raise ApiError(f"Error creating tax: {e}")


def create_catalog_category(
    name: str,
    idempotency_key: str = None
):
    """
    Creates a new category in the Square catalog.

    Args:
        name: The name of the category (required)
        idempotency_key: Unique key for idempotency (auto-generated if not provided)

    Returns:
        The created category object

    Raises:
        ApiError: If the Square API returns an error
    """
    if idempotency_key is None:
        idempotency_key = str(uuid.uuid4())

    category_object = {
        "id": "#category",
        "type": "CATEGORY",
        "category_data": {
            "name": name
        }
    }

    try:
        response = client.catalog.batch_upsert(
            idempotency_key=idempotency_key,
            batches=[{"objects": [category_object]}]
        )
        print(f"Category created successfully")
        if response.objects:
            for obj in response.objects:
                print(f"  - ID: {obj.id}, Type: {obj.type}")
        return response
    except ApiError as e:
        raise ApiError(f"Error creating category: {e}")
