from square import Square, locations
from square.environment import SquareEnvironment
from square.core import request_options
from square.core.api_error import ApiError
from dotenv import load_dotenv
import os
import uuid

from square.types.location import Location

load_dotenv()

client = Square(
        environment= SquareEnvironment.SANDBOX,
        token = os.getenv("ACCESS_TOKEN")
    )

def test_connection():
    
    print(f"Client:{client}")

    try:
        response = client.locations.list()
        for locations in response.locations:
            print(f"The locations for the response {locations}")
    
    except ApiError as e:
        raise ApiError(f"Error with the square api{e}")


def display_customers():

    
    try:
        customers = client.customers.list(
        limit = 10,
        sort_field = "DEFAULT",
        sort_order = "DESC"
    )

        print(f"Showcasing customer connection: {customers}")
        for customer in customers:
            print(
        f"Customer: ID: {customer.id}, "
        f"Version: {customer.version}, "
        f"Given name: {customer.given_name}, "
        f"Family name: {customer.family_name}"
    )

    except ApiError as e:
        raise ApiError(f"Error in the display customer section: {e}")



def prevent_duplicate():
    try:
        purchase = client.orders.create(
            idempotency_key = str(uuid.uuid4()),
            orders = {
                "location_id":location.id
            }
        )

        return purchase
    except ApiError as e:
        raise ApiError(f"Error in the prevent duplicate function: {e}")

def update_customer_info(customer_id):
    try:
        response = client.customers.update(
            customer_id = customer_id, # assuming this exist
            given_name = "Jon", 
            family_name = "Snow",
            version = 7,
        )

        print(f"Response: {response}")

        customer = response
        print(
        f"Customer: ID: {customer.id}, "
        f"Version: {customer.version}, "
        f"Given name: {customer.given_name}, "
        f"Family name: {customer.family_name}"
        )
    
    except ApiError as e:
        raise ApiError(f"Error in updating the customer info{e}")


def clear_api_field():
    optional = client.locations.update(
        location_id = "M8AKAD8160XGR", # Place holder for now
        location = {
            "website_url": "https://developer.squareup.com",
            "twitter_username": None

        }
    )

def update_order():
    update_order = client.orders.update(
        order_id = "A4BMDU4438ZLB",# place holder
        order = {
            "reference_id": "Order1322",
            "ticket_name": None
        },
        request_options = request_options(
            additional_headers={"X-Clear-Null": "true"}
        )
    )

if __name__ == "__main__":
    test_connection()
    #display_customers()
    #update_customer_info()