from middleware.auth_middleware import token_required
from flask import Blueprint, request, jsonify
from services.user_service import create_user,get_user_active
from services.security_service import get_hashed_password
from helpers.request_helper import ok_200,error_400,error_500

bp = Blueprint('user', __name__)

# user/create
@bp.route('/create', methods=["POST"])
@token_required
def create(current_user):
  try:
    data = request.json
    if not data:
      return error_400('Please provide user details','Bad request')
    
    old_user = get_user_active(data["username"])
    if not old_user:
      password = get_hashed_password(data["password"])
      new_user = create_user(data,password)
      if new_user > 0:
        return ok_200('User created successfully', new_user) 
    else :
      return error_400('Cannot duplicate username','Bad request')
      
  except Exception as e:
    return error_500('Something went wrong', str(e))
  return error_400('Something went wrong','Bad request')