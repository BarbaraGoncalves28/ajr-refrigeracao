from getpass import getpass

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import select

from app.core.security import hash_password
from app.database.connection import SessionLocal
from app.modules.users.models.user import User
from app.modules.users.repositories.user_repository import create_user


def main() -> None:
    print("\n=== Criar administrador AJR Refrigeração ===\n")

    full_name = input("Nome completo: ").strip()
    email = input("E-mail: ").strip().lower()

    if not full_name:
        print("O nome completo é obrigatório.")
        return

    try:
        email = str(TypeAdapter(EmailStr).validate_python(email))
    except ValidationError:
        print("Informe um endereço de e-mail válido.")
        return

    password = getpass("Senha: ")
    password_confirmation = getpass("Confirme a senha: ")

    if len(password) < 8:
        print("A senha precisa ter pelo menos 8 caracteres.")
        return

    if password != password_confirmation:
        print("As senhas não coincidem.")
        return

    with SessionLocal() as db:
        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("Já existe um usuário cadastrado com esse e-mail.")
            return

        user = create_user(
            db=db,
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
        )

        print("\nAdministrador criado com sucesso!")
        print(f"Nome: {user.full_name}")
        print(f"E-mail: {user.email}")
        print(f"ID: {user.id}")


if __name__ == "__main__":
    main()