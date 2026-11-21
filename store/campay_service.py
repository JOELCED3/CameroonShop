
import os

from campay.sdk import Client as CamPayClient


def get_campay_client():
    """
    Creates a CamPay client using credentials
    stored in the environment variables.
    """

    username = os.getenv("CAMPAY_APP_USERNAME")
    password = os.getenv("CAMPAY_APP_PASSWORD")
    environment = os.getenv("CAMPAY_ENVIRONMENT", "DEV")

    if not username or not password:
        raise ValueError("CamPay credentials are not configured.")

    return CamPayClient({
        "app_username": username,
        "app_password": password,
        "environment": environment,
    })


def initiate_payment(payment):
    """
    Starts a Mobile Money collection through CamPay.
    """

    client = get_campay_client()

    response = client.initCollect({
        "amount": str(payment.amount),
        "currency": "XAF",
        "from": payment.phone,
        "description": f"CameroonShop order {payment.order.order_number}",
        "external_reference": str(payment.external_reference),
    })

    return response


def check_payment_status(reference):
    """
    Retrieves the actual transaction status from CamPay.
    """

    client = get_campay_client()

    return client.get_transaction_status({
        "reference": reference
    })
