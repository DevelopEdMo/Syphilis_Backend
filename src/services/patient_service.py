from sqlalchemy import and_
from models.data.syphilis import Session, Paciente

def create_patient (patient):
   # Si viene con id, verificar que existe y retornarlo
   if "id" in patient and patient["id"]:
      session = Session()
      existing = session.query(Paciente).filter(Paciente.id == patient["id"]).first()
      session.close()
      if existing:
         return patient["id"]
   
   session = Session()
   where = and_(Paciente.documento == patient["documento"])
   old =  session.query(Paciente).filter(where).first()
   if old:
      # Actualizar campos demográficos si vienen en el request
      if "tipo_documento" in patient:
         old.tipo_documento = patient.get("tipo_documento")
      if "edad" in patient:
         old.edad = patient.get("edad")
      if "etnia" in patient:
         old.etnia = patient.get("etnia")
      if "municipio_residencia" in patient:
         old.municipio_residencia = patient.get("municipio_residencia")
      if "nombre_completo" in patient and patient["nombre_completo"]:
         old.nombre_completo = patient["nombre_completo"]
      if "autoriza_datos" in patient:
         old.autoriza_datos = patient.get("autoriza_datos")
      session.commit()
      id = old.id
      session.close()
      return id
   
   paciente = Paciente()
   paciente.nombre_completo = patient.get("nombre_completo", "")
   paciente.documento = patient["documento"]
   paciente.tipo_documento = patient.get("tipo_documento")
   paciente.edad = patient.get("edad")
   paciente.etnia = patient.get("etnia")
   paciente.municipio_residencia = patient.get("municipio_residencia")
   paciente.autoriza_datos = patient.get("autoriza_datos", 0)

   session.add(paciente)
   session.commit()
   
   id = paciente.id

   session.close()
   return id
   
   
def filter_by_document (id):
   session = Session()
   patient = session.query(Paciente).filter(Paciente.documento == id).first()
   data = {}
   
   if patient:
      data = patient.as_dict()
   
   session.close()
   return data