
import json
from middleware.auth_middleware import token_required
from flask import Blueprint, request
from helpers.request_helper import ok_200,error_500
from services.content_service import get_content_page, update_or_create_content_page

bp = Blueprint('content', __name__)

# content/list
@bp.route('/list', methods=["GET"])
@token_required
def content(current_user):
  try:
    lastupdate = str(request.args.get('lastupdate') or "2020-01-01 00:00:00") 
    module = request.args.get('module')
    
    if not module:
      return error_500('Request validation','params not listed')
    
    content = get_content_page(lastupdate,module);
    return  {"data": content},200
      
  except Exception as e:
    return error_500('Something went wrong', str(e))


# content/update
@bp.route('/update', methods=["POST"])
@token_required
def update(current_user):
  try:
    data = request.json
    
    if not data:
      return error_500('Request validation','params not listed')
    
    check = update_or_create_content_page(data);
    return  {"data": check},200
      
  except Exception as e:
    return error_500('Something went wrong', str(e))
