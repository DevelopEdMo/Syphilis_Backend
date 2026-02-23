from models.data.syphilis import Session, Visita, VisitaEncuesta
from datetime import datetime

def create_visit (id_paciente, id_medico, data):
   # Campos opcionales con valores por defecto
   dispositivo = data.get("dispositivo", "unknown")
   posicion = data.get("posicion", {"latitud": 0, "longitud": 0})
   
   session = Session()
   
   visita = Visita()
   visita.id_medico = id_medico
   visita.id_paciente = id_paciente
   visita.dispositivo = dispositivo
   visita.posicion_latitud = float(posicion.get("latitud", 0))
   visita.posicion_longitud = float(posicion.get("longitud", 0))
   visita.fch_genera = datetime.now()
   
   # Campos opcionales con valores por defecto
   visita.imc = data.get("imc", "0")
   visita.etnia = data.get("etnia", "NA")
   visita.num_partos = data.get("num_partos", 0)
   visita.num_cesareas = data.get("num_cesareas", 0)
   visita.num_abortos = data.get("num_abortos", 0)
   visita.ten_sistolica = data.get("ten_sistolica", 0)
   visita.ten_diastolica = data.get("ten_diastolica", 0)
   visita.frec_cardiaca = data.get("frec_cardiaca", 0)
   visita.saturacion = data.get("saturacion", 0)
   visita.edad_gestacional = data.get("edad_gestacional", 0)
   visita.edad_paciente = data.get("edad_paciente", 0)
   visita.tipo_paciente = data.get("tipo_paciente", "NA")
   visita.list_antecedentes = data.get("list_antecedentes", {})
   visita.list_alarmas = data.get("list_alarmas", {})
   visita.num_gravida = data.get("num_gravida", 0)
   
   session.add(visita)
   session.commit()
   
   id = visita.id
   session.close()
   return id

def map_to_visit(id_visita, row):
   data = VisitaEncuesta()
   data.id_visita = id_visita
   data.id_dato_encuesta = row["id_dato_encuesta"]
   # Asegurar que value sea un entero
   try:
      data.value = int(row["value"]) if row["value"] else 0
   except (ValueError, TypeError):
      print(f"[ADD ANSWERS] ⚠️ Invalid value for answer: {row.get('value')}, using 0")
      data.value = 0
   data.text = str(row["text"]) if row["text"] else ""
   return data

def add_answers(id_visita, respuestas):
   try:
      print(f"[ADD ANSWERS] Adding {len(respuestas)} answers for visit {id_visita}")
      session = Session()
      
      data = [map_to_visit(id_visita, row) for row in respuestas]
      print(f"[ADD ANSWERS] Mapped {len(data)} answers")
      
      session.add_all(data)
      session.commit()
      print(f"[ADD ANSWERS] ✅ Successfully added answers")
      session.close()
   except Exception as e:
      print(f"[ADD ANSWERS] ❌ Error adding answers: {str(e)}")
      import traceback
      traceback.print_exc()
      session.close()
      raise