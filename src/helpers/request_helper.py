from flask import jsonify

def error_400 (message, error):
    return __create_message(message,None,error), 400

def error_401 (message):
    return __create_message(message,None,"Unauthorized"), 401

def error_403 (message,error):
    return __create_message(message,None,error), 400

def error_404 (message, error):
    return __create_message(message,None,error), 404

def error_500(error,message) : 
     return __create_message(message,None,error), 500

def ok_200 (message,data):
    return __create_message(message,data,None), 200
    
def __create_message(message,data,error):
    return jsonify({
        "message":message,
        "error": error,
        "data": data})