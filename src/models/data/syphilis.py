from flask_sqlalchemy import SQLAlchemy
from typing import List

from sqlalchemy import DateTime, Double, ForeignKeyConstraint, Index, Integer, JSON, SmallInteger, String, create_engine
from sqlalchemy.dialects.mysql import TINYINT
from sqlalchemy.orm import Mapped, DeclarativeBase, sessionmaker, mapped_column, relationship
from sqlalchemy.orm.base import Mapped

from config import SQLALCHEMY_DATABASE_URI

class Base(DeclarativeBase):
    def as_dict(self):
       result = {}
       for c in self.__table__.columns:
           value = getattr(self, c.name)
           # Si el valor es None, mantenerlo como None
           if value is None:
               result[c.name] = None
           # Si es un campo JSON, asegurarse de que se serialice correctamente
           # OJO - cambia por el form del paciente que aun no esta definido
           elif type(c.type).__name__ == 'JSON' or isinstance(c.type, JSON):
               # Si ya es un dict/list, mantenerlo así (SQLAlchemy ya lo parsea)
               if isinstance(value, (dict, list)):
                   result[c.name] = value
               # Si es string, intentar parsearlo (por si acaso)
               elif isinstance(value, str):
                   try:
                       import json
                       result[c.name] = json.loads(value)
                   except:
                       result[c.name] = value
               else:
                   result[c.name] = value
           else:
               result[c.name] = value
       return result

db = SQLAlchemy(model_class=Base)
engine = create_engine(SQLALCHEMY_DATABASE_URI)
Session = sessionmaker()
Session.configure(bind=engine)

class Desenlace(Base):
    __tablename__ = 'desenlace'

    id = mapped_column(Integer, primary_key=True)
    nombre = mapped_column(String(200), nullable=False)
    es_texto = mapped_column(TINYINT, nullable=False)
    fch_genera = mapped_column(DateTime, nullable=False)


class Encuesta(Base):
    __tablename__ = 'encuesta'

    id = mapped_column(Integer, primary_key=True)
    nombre = mapped_column(String(100), nullable=False)
    orden = mapped_column(Integer, nullable=False)
    fch_genera = mapped_column(DateTime, nullable=False)
    activo = mapped_column(TINYINT, nullable=False)
    initpage = mapped_column(String(200))

    encuesta_datos: Mapped[List['EncuestaDatos']] = relationship('EncuestaDatos', uselist=True, back_populates='encuesta')


class Medico(Base):
    __tablename__ = 'medico'

    id = mapped_column(Integer, primary_key=True)
    nombre = mapped_column(String(250), nullable=False)
    documento = mapped_column(String(15), nullable=False)
    empresa = mapped_column(String(45), nullable=False)
    fch_genera = mapped_column(DateTime, nullable=False)

    usuario: Mapped[List['Usuario']] = relationship('Usuario', uselist=True, back_populates='medico')
    visita: Mapped[List['Visita']] = relationship('Visita', uselist=True, back_populates='medico')


class Paciente(Base):
    __tablename__ = 'paciente'

    id = mapped_column(Integer, primary_key=True)
    documento = mapped_column(String(15), nullable=False)
    nombre_completo = mapped_column(String(300), nullable=False)
    tipo_documento = mapped_column(String(10), nullable=True)
    edad = mapped_column(SmallInteger, nullable=True)
    etnia = mapped_column(String(100), nullable=True)
    municipio_residencia = mapped_column(String(200), nullable=True)
    autoriza_datos = mapped_column(TINYINT, nullable=True, default=0)

    visita: Mapped[List['Visita']] = relationship('Visita', uselist=True, back_populates='paciente')


class PacienteDesenlace(Base):
    __tablename__ = 'paciente_desenlace'
    __table_args__ = (
        Index('id_desenlace_paciente_idx', 'id_paciente'),
        Index('id_paciente_desenlace_idx', 'id_desenlace'),
        Index('id_paciente_medico_idx', 'id_medico')
    )

    id = mapped_column(Integer, primary_key=True)
    id_paciente = mapped_column(Integer, nullable=False)
    id_medico = mapped_column(Integer, nullable=False)
    id_desenlace = mapped_column(Integer, nullable=False)
    texto = mapped_column(String(45), nullable=False)
    fch_genera = mapped_column(DateTime, nullable=False)


class EncuestaDatos(Base):
    __tablename__ = 'encuesta_datos'
    __table_args__ = (
        ForeignKeyConstraint(['id_encuesta'], ['encuesta.id'], name='id_encuesta_dato'),
        Index('id_encuesta_dato_idx', 'id_encuesta')
    )

    id = mapped_column(Integer, primary_key=True)
    id_encuesta = mapped_column(Integer, nullable=False)
    tipo = mapped_column(String(200), nullable=False)
    contenido = mapped_column(JSON, nullable=False)
    orden = mapped_column(Integer, nullable=False)
    activo = mapped_column(TINYINT, nullable=False)
    terminar_visita = mapped_column(TINYINT)
    alarma = mapped_column(TINYINT)

    encuesta: Mapped['Encuesta'] = relationship('Encuesta', back_populates='encuesta_datos')
    visita_encuesta: Mapped[List['VisitaEncuesta']] = relationship('VisitaEncuesta', uselist=True, back_populates='encuesta_datos')


class Usuario(Base):
    __tablename__ = 'usuario'
    __table_args__ = (
        ForeignKeyConstraint(['id_medico'], ['medico.id'], name='ID_MEDICO'),
        Index('ID_MEDICO_idx', 'id_medico')
    )

    id = mapped_column(Integer, primary_key=True)
    id_medico = mapped_column(Integer, nullable=False)
    nombreusuario = mapped_column(String(350), nullable=False)
    contrasena = mapped_column(String(350), nullable=False)
    activo = mapped_column(TINYINT, nullable=False)

    medico: Mapped['Medico'] = relationship('Medico', back_populates='usuario')


class Visita(Base):
    __tablename__ = 'visita'
    __table_args__ = (
        ForeignKeyConstraint(['id_medico'], ['medico.id'], name='id_visita_medico'),
        ForeignKeyConstraint(['id_paciente'], ['paciente.id'], name='id_visita_paciente'),
        Index('id_paciente_visita_idx', 'id_medico'),
        Index('id_paciente_x_medico_idx', 'id_paciente')
    )

    id = mapped_column(Integer, primary_key=True)
    id_medico = mapped_column(Integer, nullable=False)
    id_paciente = mapped_column(Integer, nullable=False)
    dispositivo = mapped_column(String(100), nullable=False)
    posicion_latitud = mapped_column(Double(asdecimal=True), nullable=False)
    posicion_longitud = mapped_column(Double(asdecimal=True), nullable=False)
    num_partos = mapped_column(SmallInteger, nullable=False)
    num_cesareas = mapped_column(SmallInteger, nullable=False)
    num_abortos = mapped_column(SmallInteger, nullable=False)
    ten_sistolica = mapped_column(SmallInteger, nullable=False)
    ten_diastolica = mapped_column(SmallInteger, nullable=False)
    frec_cardiaca = mapped_column(SmallInteger, nullable=False)
    saturacion = mapped_column(SmallInteger, nullable=False)
    edad_gestacional = mapped_column(SmallInteger, nullable=False)
    edad_paciente = mapped_column(SmallInteger, nullable=False)
    fch_genera = mapped_column(DateTime, nullable=False)
    tipo_paciente = mapped_column(String(100), nullable=False)
    list_antecedentes = mapped_column(JSON, nullable=False)
    list_alarmas = mapped_column(JSON, nullable=False)
    num_gravida = mapped_column(SmallInteger, nullable=False)
    etnia = mapped_column(String(100), nullable=False)
    imc = mapped_column(String(50), nullable=False)

    medico: Mapped['Medico'] = relationship('Medico', back_populates='visita')
    paciente: Mapped['Paciente'] = relationship('Paciente', back_populates='visita')
    visita_encuesta: Mapped[List['VisitaEncuesta']] = relationship('VisitaEncuesta', uselist=True, back_populates='visita')


class VisitaEncuesta(Base):
    __tablename__ = 'visita_encuesta'
    __table_args__ = (
        ForeignKeyConstraint(['id_dato_encuesta'], ['encuesta_datos.id'], name='id_dato_encuesta'),
        ForeignKeyConstraint(['id_visita'], ['visita.id'], name='id_visita'),
        Index('id_dato_encuesta_idx', 'id_dato_encuesta'),
        Index('id_visita_encuesta_idx', 'id_visita')
    )

    id = mapped_column(Integer, primary_key=True)
    id_visita = mapped_column(Integer, nullable=False)
    id_dato_encuesta = mapped_column(Integer, nullable=False)
    value = mapped_column(Integer, nullable=False)
    text = mapped_column(String(200), nullable=False)

    encuesta_datos: Mapped['EncuestaDatos'] = relationship('EncuestaDatos', back_populates='visita_encuesta')
    visita: Mapped['Visita'] = relationship('Visita', back_populates='visita_encuesta')