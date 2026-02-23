
from flask import Flask
from flask_migrate import Migrate
from models.data.syphilis import db
from controllers import auth_controller, user_controller, content_controller
from controllers import visit_controller, patient_controller, outcome_controller
from helpers.request_helper import error_403,error_404

def initialize():
    app = Flask(__name__)  
    app.config.from_object('config')
    db.init_app(app) 
    return app

app = initialize() 
app.register_blueprint(auth_controller.bp, url_prefix='/auth')
app.register_blueprint(user_controller.bp, url_prefix='/user')
app.register_blueprint(content_controller.bp, url_prefix='/content')
app.register_blueprint(visit_controller.bp, url_prefix='/visit')
app.register_blueprint(patient_controller.bp, url_prefix='/patient')
app.register_blueprint(outcome_controller.bp, url_prefix='/outcome')

migrate = Migrate(app, db) 

@app.errorhandler(403)
def forbidden(e):
    return error_403('Forbidden',str(e))

@app.errorhandler(404)
def forbidden(e):
    return error_404('Endpoint Not Found',str(e))

if __name__ == '__main__':
    app.run()