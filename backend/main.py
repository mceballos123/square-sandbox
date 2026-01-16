from square import Square
from square.environment import SquareEnvironment
from square.core.api_error import ApiError
from dotenv import load_dotenv
import os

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


if __name__ == "__main__":
    #test_connection()
    display_customers()