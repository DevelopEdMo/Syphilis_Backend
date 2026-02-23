from models.data.syphilis import db,Session, Usuario,Medico
from datetime import datetime

def extract_user_data (id):
   session = Session()
   user = session.query(Usuario).filter(Usuario.id == id).first()
   data = {
        "id" : user.id,
        "nombre" : user.medico.nombre,
        "empresa" : user.medico.empresa,
    }
   session.close()
   return data

def get_user_active (username):
   session = Session()
   user = session.query(Usuario).filter(Usuario.nombreusuario == username, Usuario.activo == True).first()
   if user: 
      data = user.as_dict()
      session.close()
      return data
   return
    
def get_user_by_id (userid):
   session = Session()
   user = session.query(Usuario).filter(Usuario.id == userid).first()
   if user: 
      data = user.as_dict()
      session.close()
      return data
   return

def create_user (user,password):
   session = Session()
   
   medico = Medico()
   medico.nombre = user["nombre"]
   medico.documento =user["documento"]
   medico.empresa =user["empresa"]
   medico.fch_genera = datetime.now()
   session.add(medico)
   session.commit()
   
   new_user = Usuario()
   new_user.id_medico = medico.id
   new_user.activo = True
   new_user.contrasena = password
   new_user.nombreusuario = user["username"]
   session.add(new_user)
   session.commit()
   
   id = new_user.id
   
   session.close()
   return id
   
   
   