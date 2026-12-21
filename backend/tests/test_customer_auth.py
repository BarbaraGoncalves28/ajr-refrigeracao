
import pytest

from app.core.config import settings
from app.core.security import hash_password, verify_password
from app.modules.customers.models.customer import Customer
from app.modules.customers.models.customer_account import CustomerAccount


REGISTER_URL = "/api/v1/customer-auth/register"
LOGIN_URL = "/api/v1/customer-auth/login"
ME_URL = "/api/v1/customer-auth/me"
LOGOUT_URL = "/api/v1/customer-auth/logout"


def registration_payload():
    return {
        "name": "Cliente de Teste",
        "phone": "62999998888",
        "whatsapp": "62999998888",
        "email": "cliente@teste.com",
        "password": "SenhaSegura123",
    }


def test_customer_registration_creates_profile_and_account(client, db_session):
    response = client.post(
        REGISTER_URL,
        json=registration_payload(),
    )

    assert response.status_code == 201
    assert response.json()["message"] == (
        "Conta criada com sucesso. Você já pode entrar."
    )

    customer = db_session.query(Customer).filter_by(
        email="cliente@teste.com"
    ).first()

    account = db_session.query(CustomerAccount).filter_by(
        email="cliente@teste.com"
    ).first()

    assert customer is not None
    assert account is not None
    assert account.customer_id == customer.id
    assert customer.name == "Cliente de Teste"


def test_customer_password_is_stored_as_hash(client, db_session):
    password = "SenhaSegura123"

    response = client.post(
        REGISTER_URL,
        json=registration_payload(),
    )

    assert response.status_code == 201

    account = db_session.query(CustomerAccount).filter_by(
        email="cliente@teste.com"
    ).first()

    assert account is not None
    assert account.password_hash != password
    assert verify_password(password, account.password_hash)


def test_customer_registration_rejects_duplicate_email(client):
    payload = registration_payload()

    first_response = client.post(REGISTER_URL, json=payload)
    second_response = client.post(REGISTER_URL, json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_customer_registration_rejects_existing_customer_email(
    client,
    db_session,
):
    customer = Customer(
        name="Cliente já cadastrado",
        phone="62999998888",
        email="cliente@teste.com",
    )

    db_session.add(customer)
    db_session.commit()

    response = client.post(
        REGISTER_URL,
        json=registration_payload(),
    )

    assert response.status_code == 409
    assert "Entre em contato com a AJR" in response.json()["detail"]

    account = db_session.query(CustomerAccount).filter_by(
        email="cliente@teste.com"
    ).first()

    assert account is None


def test_customer_login_with_valid_credentials(client):
    client.post(
        REGISTER_URL,
        json=registration_payload(),
    )

    response = client.post(
        LOGIN_URL,
        json={
            "email": "cliente@teste.com",
            "password": "SenhaSegura123",
        },
    )

    assert response.status_code == 200
    assert settings.CUSTOMER_AUTH_COOKIE_NAME in response.cookies
    assert "HttpOnly" in response.headers["set-cookie"]


def test_customer_login_rejects_invalid_password(client):
    client.post(
        REGISTER_URL,
        json=registration_payload(),
    )

    response = client.post(
        LOGIN_URL,
        json={
            "email": "cliente@teste.com",
            "password": "SenhaIncorreta123",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "E-mail ou senha incorretos."


def test_customer_session_returns_authenticated_customer(client):
    client.post(
        REGISTER_URL,
        json=registration_payload(),
    )

    client.post(
        LOGIN_URL,
        json={
            "email": "cliente@teste.com",
            "password": "SenhaSegura123",
        },
    )

    response = client.get(ME_URL)

    assert response.status_code == 200
    assert response.json()["name"] == "Cliente de Teste"
    assert response.json()["email"] == "cliente@teste.com"
    assert response.json()["phone"] == "62999998888"


def test_customer_session_requires_authentication(client):
    response = client.get(ME_URL)

    assert response.status_code == 401


def test_customer_token_cannot_access_admin_routes(client):
    client.post(
        REGISTER_URL,
        json=registration_payload(),
    )

    client.post(
        LOGIN_URL,
        json={
            "email": "cliente@teste.com",
            "password": "SenhaSegura123",
        },
    )

    customer_token = client.cookies.get(
        settings.CUSTOMER_AUTH_COOKIE_NAME
    )

    assert customer_token is not None

    client.cookies.set(
        settings.AUTH_COOKIE_NAME,
        customer_token,
    )

    response = client.get("/api/v1/customers")

    assert response.status_code == 401


def test_inactive_customer_account_cannot_login(client, db_session):
    customer = Customer(
        name="Cliente Inativo",
        phone="62999998888",
        email="inativo@teste.com",
        is_active=True,
    )

    db_session.add(customer)
    db_session.flush()

    account = CustomerAccount(
        customer_id=customer.id,
        email="inativo@teste.com",
        password_hash=hash_password("SenhaSegura123"),
        is_active=False,
    )

    db_session.add(account)
    db_session.commit()

    response = client.post(
        LOGIN_URL,
        json={
            "email": "inativo@teste.com",
            "password": "SenhaSegura123",
        },
    )

    assert response.status_code == 401


def test_customer_logout_clears_customer_cookie(client):
    client.post(
        REGISTER_URL,
        json=registration_payload(),
    )

    client.post(
        LOGIN_URL,
        json={
            "email": "cliente@teste.com",
            "password": "SenhaSegura123",
        },
    )

    response = client.post(LOGOUT_URL)

    assert response.status_code == 204
    assert settings.CUSTOMER_AUTH_COOKIE_NAME not in response.cookies
