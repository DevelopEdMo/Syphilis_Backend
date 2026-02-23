from datetime import datetime
from models.data.syphilis import Session, PacienteDesenlace
from services.patient_service import create_patient

def create_outcome (id_medico, paciente, outcomes):
    id_patient = create_patient(paciente)
    session = Session()
    generated = datetime.now()
    
    data = [map_to_outcome(id_medico, id_patient, row, generated) for row in outcomes]

    session.add_all(data)
    session.commit()
    session.close()
    return "Success"
   
   
def map_to_outcome(id_medico, id_patient, row, generated):
   data = PacienteDesenlace()
   data.id_paciente = id_patient
   data.id_medico = id_medico
   data.id_desenlace = row["id"]
   data.texto = row["value"]
   data.fch_genera = generated
   return data