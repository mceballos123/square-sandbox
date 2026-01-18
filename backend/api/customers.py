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


def create_customer(
    given_name: str = None,
    family_name: str = None,
    company_name: str = None,
    nickname: str = None,
    email_address: str = None,
    phone_number: str = None,
    address: dict = None,
    reference_id: str = None,
    note: str = None,
    birthday: str = None,
    idempotency_key: str = None
):
    """
    Creates a new customer in the Square sandbox.

    At least one of the following must be provided:
    - given_name
    - family_name
    - company_name
    - email_address
    - phone_number

    Args:
        given_name: First name (max 300 chars)
        family_name: Last name (max 300 chars)
        company_name: Business name (max 500 chars)
        nickname: Nickname (max 100 chars)
        email_address: Email (max 254 chars)
        phone_number: Phone number (9-16 digits, optional + prefix)
        address: Dict with address_line_1, address_line_2, locality,
                 administrative_district_level_1, postal_code, country
        reference_id: Optional second ID for external systems (max 100 chars)
        note: Custom note
        birthday: Birthday in YYYY-MM-DD or MM-DD format
        idempotency_key: Unique key for idempotency (auto-generated if not provided)

    Returns:
        The created customer object

    Raises:
        ApiError: If the Square API returns an error
        ValueError: If no required field is provided
    """
    if not any([given_name, family_name, company_name, email_address, phone_number]):
        raise ValueError(
            "At least one of given_name, family_name, company_name, "
            "email_address, or phone_number must be provided"
        )

    if idempotency_key is None:
        idempotency_key = str(uuid.uuid4())

    request_body = {
        "idempotency_key": idempotency_key
    }

    if given_name:
        request_body["given_name"] = given_name
    if family_name:
        request_body["family_name"] = family_name
    if company_name:
        request_body["company_name"] = company_name
    if nickname:
        request_body["nickname"] = nickname
    if email_address:
        request_body["email_address"] = email_address
    if phone_number:
        request_body["phone_number"] = phone_number
    if address:
        request_body["address"] = address
    if reference_id:
        request_body["reference_id"] = reference_id
    if note:
        request_body["note"] = note
    if birthday:
        request_body["birthday"] = birthday

    try:
        response = client.customers.create(**request_body)
        print(f"Customer created successfully: {response.customer.id}")
        return response.customer
    except ApiError as e:
        raise ApiError(f"Error creating customer: {e}")
