
from flask import Blueprint, request
from services import security_service,user_service
from helpers.request_helper import error_400,ok_200,error_500,error_401

bp = Blueprint('auth', __name__)

@bp.route('/token', methods=['POST'])
def authenticate ():
   try:
        data = request.json
        if not data:
            return error_400('Please provide user details','Bad request')   
        user = user_service.get_user_active(data['username']) 
        if user:
                is_same_password = security_service.check_password(data['password'],user['contrasena'])
                if is_same_password is True:
                    user_data = user_service.extract_user_data(user['id'])
                    token = security_service.encode_token(user_data)
                    return ok_200('Successfully fetched auth token', {
                        "token" : token,
                        "data" : user_data
                    })
        return error_401('invalid username or password')
   except Exception as e:
        return error_500('Something went wrong', str(e))
