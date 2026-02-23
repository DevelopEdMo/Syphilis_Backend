from functools import wraps
from flask import request, abort
from services import security_service
from services import user_service
from helpers.request_helper import error_401,error_500
import jwt

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(' ')[1]
        if not token:
            return error_401('Authentication Token is missing!')
        try:
            data= security_service.decode_token(token)
            current_user = user_service.get_user_by_id(data['id'])
            if current_user is None:
                return error_401('Invalid Authentication token!')
            if not current_user["activo"]:
                abort(403)
        except jwt.ExpiredSignatureError:
            # Token expirado - devolver 401
            return error_401('Token has expired. Please login again.')
        except jwt.InvalidTokenError:
            # Token inválido - devolver 401
            return error_401('Invalid Authentication token!')
        except Exception as e:
            # Otros errores inesperados - devolver 500
            return error_500('Something went wrong',str(e))
        return f(current_user, *args, **kwargs)

    return decorated