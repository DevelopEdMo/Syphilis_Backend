from middleware.auth_middleware import token_required
from flask import Blueprint, request
from helpers.request_helper import ok_200,error_500
from services.outcome_service import create_outcome

bp = Blueprint('outcome', __name__)

# content/list
@bp.route('/create', methods=["POST"])
@token_required
def content(current_user):
  try:
    data = request.json
    
    if not request:
        return error_500('Request validation','params not listed')
  
    paciente = data["paciente"]
    list_data = list(data["list"])
    
    content = create_outcome(current_user["id_medico"], paciente, list_data)
    return  { "data": content}, 200
      
  except Exception as e:
    return error_500('Something went wrong', str(e))
