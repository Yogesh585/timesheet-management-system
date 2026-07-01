from flask_jwt_extended import create_access_token


def create_token(user):
    additional_claims = {
        "role": user.role,
        "email": user.email,
        "name": user.name
    }
    return create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims
    )
