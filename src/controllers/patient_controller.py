from middleware.auth_middleware import token_required
from flask import Blueprint, request
from helpers.request_helper import error_500, error_400, ok_200
from services.patient_service import filter_by_document, create_patient

bp = Blueprint('patient', __name__)

# patient/find
@bp.route('/find', methods=["GET"])
@token_required
def content(current_user):
  try:
    id = str(request.args.get('id'))
    content = filter_by_document(id)
    return  { "data" : content }, 200
      
  except Exception as e:
    return error_500('Something went wrong', str(e))

# patient/create
@bp.route('/create', methods=["POST"])
@token_required
def create(current_user):
  try:
    data = request.json
    print(f"[PATIENT CREATE] Received request from user: {current_user.get('id_medico')}")
    print(f"[PATIENT CREATE] Request data: {data}")
    
    if not data:
      print("[PATIENT CREATE] ❌ No data provided")
      return error_400('Please provide patient data', 'Bad request')
    
    # Validar campos requeridos
    if "documento" not in data:
      print("[PATIENT CREATE] ❌ No documento provided")
      return error_400('Please provide documento', 'Bad request')
    if "nombre_completo" not in data:
      print("[PATIENT CREATE] ❌ No nombre_completo provided")
      return error_400('Please provide nombre_completo', 'Bad request')
    
    # Crear o actualizar paciente
    print(f"[PATIENT CREATE] Creating/updating patient: {data}")
    patient_id = create_patient(data)
    print(f"[PATIENT CREATE] ✅ Patient created/updated with ID: {patient_id}")
    
    return ok_200('Patient created/updated successfully', patient_id)
      
  except Exception as e:
    import traceback
    print(f"[PATIENT CREATE] ❌ Exception occurred: {str(e)}")
    print(f"[PATIENT CREATE] Exception type: {type(e).__name__}")
    print(f"[PATIENT CREATE] Traceback:")
    traceback.print_exc()
    return error_500('Something went wrong', str(e))
