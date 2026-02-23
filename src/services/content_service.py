from flask import jsonify
from datetime import datetime
from sqlalchemy import and_
from models.data.syphilis import Encuesta, Desenlace, EncuestaDatos, Session

def get_content_page (date : str, module):
    session = Session()
    
    try:
        # Intentar parsear la fecha en diferentes formatos
        date_str = date.replace("Z", "").strip()
        # Intentar formato ISO primero
        try:
            date_obj = datetime.fromisoformat(date_str)
        except:
            # Intentar formato "YYYY-MM-DD HH:MM"
            try:
                date_obj = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
            except:
                # Intentar formato "YYYY-MM-DD HH:MM:SS"
                try:
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
                except:
                    # Si todo falla, usar una fecha muy antigua para traer todo
                    date_obj = datetime(2000, 1, 1)
    except:
        # Si falla completamente, usar una fecha muy antigua para traer todo
        date_obj = datetime(2000, 1, 1)
    
    # Buscar encuesta por nombre (sin filtro de fecha primero para asegurar que existe)
    encuesta = session.query(Encuesta).filter(Encuesta.nombre == module).first()
    
    if not encuesta:
        session.close()
        return {}
    
    # Si la encuesta existe, verificar si tiene actualizaciones recientes
    # Si fch_genera es mayor que date_obj, significa que hay actualizaciones
    # Si no, devolvemos la encuesta de todas formas (primera vez o sin actualizaciones)
    if encuesta.fch_genera <= date_obj:
        # No hay actualizaciones, pero devolvemos la encuesta de todas formas
        # para que el frontend tenga los datos iniciales
        pass
    
    # Obtener todas las páginas de la encuesta (activas)
    pages = session.query(EncuestaDatos).filter(
        EncuestaDatos.id_encuesta == encuesta.id,
        EncuestaDatos.activo == True
    ).all()
    
    # Obtener desenlaces actualizados
    outcome = session.query(Desenlace).filter(Desenlace.fch_genera > date_obj).all()
    
    data = encuesta.as_dict()
    pages_dict = list(map(lambda n : n.as_dict(), pages)) if pages else []
    desenlaces_dict = list(map(lambda n : n.as_dict(), list(outcome))) if outcome else []
   
    session.close()
    
    result = {
        'encuesta' : data,
        'paginas' : pages_dict,
        'desenlaces' : desenlaces_dict,
        'systemUpdatedAt': datetime.utcnow().isoformat()
    }
    
    return result
    
    
def update_content_date() :
    session = Session()
    # Actualizar para usar el módulo de sífilis
    # Si tienes una encuesta con nombre diferente, cambiar aquí
    where = and_(Encuesta.nombre =="SIFILIS")  # Cambiar a "GESTAPP" si se usa el módulo anterior
    encuesta = session.query(Encuesta).filter(where).first()
    if encuesta:
        encuesta.fch_genera = datetime.now()
        session.commit()
    
    session.close()
    
def update_or_create_content_page (data_content):
    updated = False
    session = Session()
    where = and_(EncuestaDatos.tipo == data_content["tipo"], 
                 EncuestaDatos.id_encuesta == data_content["id_encuesta"])
    
    dato_encuesta = session.query(EncuestaDatos).filter(where).first()
    if not dato_encuesta:
        updated = False
        dato_encuesta = EncuestaDatos()
        dato_encuesta.activo = data_content.get("activo", True)
        dato_encuesta.contenido = data_content["contenido"]
        dato_encuesta.id_encuesta =  data_content["id_encuesta"]
        dato_encuesta.tipo =  data_content["tipo"]
        dato_encuesta.terminar_visita = data_content.get("terminar_visita", 0)
        dato_encuesta.orden = data_content.get("orden", 0)
        dato_encuesta.alarma = data_content.get("alarma", 0)
        session.add(dato_encuesta)
        session.commit()
    else :
        updated = True
        dato_encuesta.contenido = data_content["contenido"]
        if "activo" in data_content:
            dato_encuesta.activo = data_content["activo"]
        if "terminar_visita" in data_content:
            dato_encuesta.terminar_visita = data_content["terminar_visita"]
        if "orden" in data_content:
            dato_encuesta.orden = data_content["orden"]
        if "alarma" in data_content:
            dato_encuesta.alarma = data_content["alarma"]
        session.commit()
        
    session.close()

    update_content_date()
    
    return {
        'status' : "UPDATED" if updated else "CREATED" }
