from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = "User"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'employee', 'guard'
    employee_id = db.Column(db.String(50), db.ForeignKey('Employee.id_employee'), nullable=True)
    guard_checkpoint_id = db.Column(db.Integer, db.ForeignKey('Checkpoint.id_checkpoint'), nullable=True)
    employee = db.relationship('Employee', backref='user', uselist=False)
    checkpoint = db.relationship('Checkpoint', backref='guards', lazy=True)

    def __repr__(self):
        return f'<User {self.username} | Role: {self.role}>'

class Employee(db.Model):
    __tablename__ = "Employee"
    id_employee = db.Column(db.String(50), primary_key=True)
    fio = db.Column(db.String(150), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), unique=True)
    email = db.Column(db.String(120), unique=True)
    position = db.Column(db.String(100), nullable=False)
    hire_date = db.Column(db.Date, nullable=False)
    photo_path = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)

class Visitor(db.Model):
    __tablename__ = "Visitor"
    id_visitor = db.Column(db.String(50), primary_key=True)
    fio = db.Column(db.String(150), nullable=False)
    document_number = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), unique=True)
    email = db.Column(db.String(120), unique=True)
    company = db.Column(db.String(150))
    purpose = db.Column(db.Text, nullable=False)
    visit_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.Boolean, default=True)

class Pass(db.Model):
    __tablename__ = "Pass"
    id_pass = db.Column(db.String(50), primary_key=True)
    pass_number = db.Column(db.Integer, unique=True, nullable=False)
    pass_type = db.Column(db.String(30), nullable=False)
    issue_date = db.Column(db.Date, nullable=False)
    expiry_date = db.Column(db.Date, nullable=False)
    access_level = db.Column(db.String(100), nullable=False)
    status = db.Column(db.Boolean, default=True)
    employee_id = db.Column(db.String(50), db.ForeignKey('Employee.id_employee', ondelete='SET NULL'))
    visitor_id = db.Column(db.String(50), db.ForeignKey('Visitor.id_visitor', ondelete='SET NULL'))
    nfc_uid = db.Column(db.String(32), index=True)

class GuestRequest(db.Model):
    __tablename__ = "GuestRequest"
    id_request = db.Column(db.Integer, primary_key=True)
    visit_fio = db.Column(db.String(150), nullable=False)
    visit_document = db.Column(db.String(50), nullable=False)
    status = db.Column(db.Boolean, default=False)
    request_date = db.Column(db.Date, default=datetime.utcnow().date, nullable=False)
    purpose = db.Column(db.Text, nullable=False)
    employee_id = db.Column(db.String(50), db.ForeignKey('Employee.id_employee', ondelete='SET NULL'))
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)

class Vehicle(db.Model):
    __tablename__ = "Vehicle"
    id_vehicle = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(20), unique=True, nullable=False)
    model = db.Column(db.String(100), nullable=False)
    status = db.Column(db.Boolean, default=True)
    employee_id = db.Column(db.String(50), db.ForeignKey('Employee.id_employee', ondelete='SET NULL'))

class Checkpoint(db.Model):
    __tablename__ = "Checkpoint"
    id_checkpoint = db.Column(db.Integer, primary_key=True)
    location = db.Column(db.String(200), nullable=False)
    access_zone = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)

class PersonEntry(db.Model):
    __tablename__ = "PersonEntry"
    id_entry = db.Column(db.BigInteger, primary_key=True)
    entry_time = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    exit_time = db.Column(db.TIMESTAMP)
    direction = db.Column(db.Boolean, nullable=False)  # True: in, False: out
    pass_id = db.Column(db.String(50), db.ForeignKey('Pass.id_pass', ondelete='CASCADE'), nullable=False, index=True)
    checkpoint_id = db.Column(db.Integer, db.ForeignKey('Checkpoint.id_checkpoint', ondelete='SET NULL'))

class VehicleEntry(db.Model):
    __tablename__ = "VehicleEntry"
    id_vehicle_entry = db.Column(db.BigInteger, primary_key=True)
    entry_time = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    exit_time = db.Column(db.TIMESTAMP)
    direction = db.Column(db.Boolean, nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('Vehicle.id_vehicle', ondelete='CASCADE'), nullable=False, index=True)
    checkpoint_id = db.Column(db.Integer, db.ForeignKey('Checkpoint.id_checkpoint', ondelete='SET NULL'))

class Incident(db.Model):
    __tablename__ = "Incident"
    id_incident = db.Column(db.BigInteger, primary_key=True)
    incident_time = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    incident_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.Boolean, default=True)
    checkpoint_id = db.Column(db.Integer, db.ForeignKey('Checkpoint.id_checkpoint', ondelete='SET NULL'))
    entry_id = db.Column(db.BigInteger, db.ForeignKey('PersonEntry.id_entry', ondelete='SET NULL'), index=True)
    vehicle_entry_id = db.Column(db.BigInteger, db.ForeignKey('VehicleEntry.id_vehicle_entry', ondelete='SET NULL'), index=True)