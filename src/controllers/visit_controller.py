from middleware.auth_middleware import token_required
from flask import Blueprint, request
from helpers.request_helper import ok_200,error_400,error_500
from services.patient_service import create_patient
from services.visit_service import add_answers, create_visit

bp = Blueprint('visit', __name__)

# user/create
@bp.route('/create', methods=["POST"])
@token_required
def create(current_user):
  try:
    data = request.json
    print(f"[VISIT CREATE] Received request from user: {current_user.get('id_medico')}")
    print(f"[VISIT CREATE] Request data: {data}")
    
    if not data:
      print("[VISIT CREATE] ❌ No data provided")
      return error_400('Please provide visit details','Bad request')
    
    # Validar campos requeridos
    if "paciente" not in data:
      print("[VISIT CREATE] ❌ No paciente data")
      return error_400('Please provide paciente data','Bad request')
    if "visit" not in data:
      print("[VISIT CREATE] ❌ No visit data")
      return error_400('Please provide visit data','Bad request')
    # answers es opcional ahora
    
    # Crear o obtener paciente
    paciente_data = data["paciente"]
    print(f"[VISIT CREATE] Creating/getting patient: {paciente_data}")
    # Si viene con id, usar ese id directamente, sino crear nuevo paciente
    if "id" in paciente_data and paciente_data["id"]:
      id_patient = paciente_data["id"]
      print(f"[VISIT CREATE] Using existing patient ID: {id_patient}")
    else:
      id_patient = create_patient(paciente_data)
      print(f"[VISIT CREATE] Created new patient with ID: {id_patient}")
    
    # Crear o usar visita existente
    visit_data = data["visit"]
    print(f"[VISIT CREATE] Processing visit with data: {visit_data}")
    # Asegurar que id_medico esté en visit_data si no viene
    if "id_medico" not in visit_data:
      visit_data["id_medico"] = current_user["id_medico"]
    
    # Si se envía un ID de visita, usar esa visita existente
    if "id" in visit_data and visit_data["id"]:
      id_visit = visit_data["id"]
      print(f"[VISIT CREATE] Using existing visit with ID: {id_visit}")
      # Verificar que la visita existe y pertenece al paciente correcto
      from models.data.syphilis import Visita, Session
      session = Session()
      existing_visit = session.query(Visita).filter(Visita.id == id_visit).first()
      session.close()
      if not existing_visit:
        print(f"[VISIT CREATE] ❌ Visit {id_visit} not found")
        return error_400('Visit not found', 'Bad request')
      if existing_visit.id_paciente != id_patient:
        print(f"[VISIT CREATE] ❌ Visit {id_visit} does not belong to patient {id_patient}")
        return error_400('Visit does not belong to this patient', 'Bad request')
    else:
      # Crear nueva visita
      id_visit = create_visit(id_patient, current_user["id_medico"], visit_data)
      print(f"[VISIT CREATE] Created new visit with ID: {id_visit}")
    
    # Agregar respuestas si vienen
    if "answers" in data and data["answers"] and len(data["answers"]) > 0:
      print(f"[VISIT CREATE] Adding {len(data['answers'])} answers")
      add_answers(id_visit, data["answers"])
      print(f"[VISIT CREATE] ✅ Successfully created visit and answers")
    else:
      print(f"[VISIT CREATE] ✅ Successfully created visit (no answers provided)")
    
    return ok_200('visit created successfully', id_visit) 
      
  except Exception as e:
    import traceback
    data = request.json
    print(f"[VISIT CREATE] ❌ Exception occurred: {str(e)}")
    print(f"[VISIT CREATE] Exception type: {type(e).__name__}")
    print(f"[VISIT CREATE] Traceback:")
    traceback.print_exc()
    print(f"[VISIT CREATE] Request data: {data}")
    return error_500('Something went wrong', str(e))