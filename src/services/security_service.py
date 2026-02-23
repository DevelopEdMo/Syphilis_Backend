
from datetime import datetime, timedelta, timezone
from flask import current_app
import jwt
import bcrypt

def get_hashed_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(password, hashed_password):
    return bcrypt.checkpw(password, hashed_password)

def encode_token (data) : 
    now = datetime.now(tz=timezone.utc)
    iat = now.timestamp()
    exp = (now+timedelta(days=1)).timestamp()
    payload = {
        'id': data['id'],
        'nombre':data['nombre'],
        'empresa': data['empresa'],
        'exp': exp,
        'iss': current_app.config['JWT_ISSUER'],
        'iat': iat
        }
    return jwt.encode(payload,
                      current_app.config['JWT_SECRECT_KEY'],
                      algorithm='HS256')
    
def decode_token (token) :
    return jwt.decode(token, 
                      current_app.config['JWT_SECRECT_KEY'], 
                      algorithms=['HS256'],
                      options={"require": ["exp", "iss", "id"]})