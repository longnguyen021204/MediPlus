import hashlib
from datetime import datetime
from enum import Enum as DbEnum

from flask_login import UserMixin
from slugify import slugify
from sqlalchemy import Column, String, Boolean, Enum, DateTime, ForeignKey, BigInteger, Double, Integer
from sqlalchemy import event
from sqlalchemy.orm import relationship

from ClinicManagement.src import db, app


class AccountRoleEnum(DbEnum):
    PATIENT = 1
    DOCTOR = 2
    NURSE = 3
    STAFF = 4
    ADMIN = 5


class BaseModel(db.Model):
    __abstract__ = True

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    created_date = Column(DateTime, default=datetime.now(), nullable=False)
    updated_date = Column(DateTime, default=datetime.now(), onupdate=datetime.now(), nullable=False)


class Account(BaseModel, UserMixin):
    __tablename__ = 'accounts'

    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    slug = Column(String(50), nullable=False, unique=True)
    active = Column(Boolean, default=True, nullable=False)
    is_confirmed = Column(Boolean, nullable=False, default=False)
    confirmed_on = Column(DateTime, nullable=True)
    avatar = Column(String(255),
                    default='https://res.cloudinary.com/duwdx2tgu/image/upload/v1733325306/user_ywoe4x.jpg')
    role = Column(Enum(AccountRoleEnum), default=AccountRoleEnum.PATIENT, nullable=False)
    user = relationship('User', backref='account', lazy=True, uselist=False)

    def __str__(self):
        return self.username

    @staticmethod
    def slugify(target, value, oldvalue, initiator):
        if value and (not target.slug or value != oldvalue):
            target.slug = slugify(value)


event.listen(Account.username, 'set', Account.slugify, retval=False)


class User(UserMixin, BaseModel):
    __tablename__ = 'users'

    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    gender = Column(String(10))
    dob = Column(DateTime)
    address = Column(String(100))
    phone_number = Column(String(11), unique=True)
    email = Column(String(50), nullable=False, unique=True)
    account_id = Column(BigInteger, ForeignKey('accounts.id', ondelete='CASCADE'), unique=True)

    patient = relationship('Patient', backref='user', lazy=True, uselist=False)
    employee = relationship('Employee', backref='user', lazy=True, uselist=False)

    @property
    def full_name(self):
        return self.last_name + ' ' + self.first_name

    def __str__(self):
        return self.full_name

    def get_id(self):
        return self.id


class Patient(db.Model):
    __tablename__ = 'patients'

    id = Column(BigInteger, ForeignKey('users.id'), primary_key=True)
    insurance_id = Column(String(20), unique=True)

    bills = relationship('Bill', backref='patient', lazy=True)
    medical_bills = relationship('MedicalBill', backref='patient', lazy=True)
    examination_schedule_list = relationship('ExaminationSchedule', backref='patient', lazy=True)


class Employee(db.Model):
    __tablename__ = 'employees'

    id = Column(BigInteger, ForeignKey('users.id'), primary_key=True)
    salary = Column(Double, default=0)
    salary_coefficient = Column(Double, default=1)

    admin = relationship('Administrator', backref='employee', lazy=True, uselist=False)
    cashier = relationship('Cashier', backref='employee', lazy=True, uselist=False)
    doctor = relationship('Doctor', backref='employee', lazy=True, uselist=False)
    nurse = relationship('Nurse', backref='employee', lazy=True, uselist=False)


class Administrator(db.Model):
    __tablename__ = 'administrators'

    id = Column(BigInteger, ForeignKey('employees.id'), primary_key=True)
    inauguration_day = Column(DateTime, nullable=False)

    regulations = relationship('Regulation', backref='administrator', lazy=True)


class Cashier(db.Model):
    __tablename__ = 'cashiers'

    id = Column(BigInteger, ForeignKey('employees.id'), primary_key=True)
    skills = Column(String(100))

    bills = relationship('Bill', backref='cashier', lazy=True)


class Nurse(db.Model):
    __tablename__ = 'nurses'

    id = Column(BigInteger, ForeignKey('employees.id'), primary_key=True)
    educational_attainment = Column(String(100), nullable=False)


class Doctor(db.Model):
    __tablename__ = 'doctors'

    id = Column(BigInteger, ForeignKey('employees.id'), primary_key=True)
    specialist = Column(String(100), nullable=False)
    years_of_experience = Column(Integer, nullable=False)

    medical_bills = relationship('MedicalBill', backref='doctor', lazy=True)


class Regulation(BaseModel):
    __tablename__ = 'regulations'

    regulation_name = Column(String(50), nullable=False, unique=True)
    regulation_code = Column(String(50), nullable=False, unique=True)
    description = Column(String(100))
    status = Column(Boolean, nullable=False, default=True)
    admin_id = Column(BigInteger, ForeignKey('administrators.id'), nullable=False)

    def __str__(self):
        return self.regulation_name


class Bill(BaseModel):
    __tablename__ = 'bills'

    medicine_money = Column(Double, nullable=False)
    pre_examination = Column(Double, nullable=False)
    total_price = Column(Double, nullable=False)
    examination_date = Column(DateTime, nullable=False)
    cashier_id = Column(BigInteger, ForeignKey('cashiers.id'), nullable=False)
    patient_id = Column(BigInteger, ForeignKey('patients.id'), nullable=False)
    medical_bill_id = Column(BigInteger, ForeignKey('medical_bills.id'), nullable=False, unique=True)


class ExaminationList(BaseModel):
    __tablename__ = 'examination_list'

    examination_date = Column(DateTime, nullable=False)
    nurse_id = Column(BigInteger, ForeignKey('nurses.id'), nullable=False)

    examination_schedule_list = relationship('ExaminationSchedule', backref='examination_list', lazy=True)


class ExaminationSchedule(BaseModel):
    __tablename__ = 'examination_schedule'

    dob = Column(DateTime, nullable=False)
    status = Column(Boolean, default=False)
    email = Column(String(50), nullable=False)
    gender = Column(String(10), nullable=False)
    address = Column(String(100), nullable=False)
    last_name = Column(String(50), nullable=False)
    first_name = Column(String(50), nullable=False)
    phone_number = Column(String(11), nullable=False)
    examination_date = Column(DateTime, nullable=False)
    examination_list_id = Column(BigInteger, ForeignKey('examination_list.id'))
    patient_id = Column(BigInteger, ForeignKey('patients.id', ondelete='CASCADE'))


class Medicine(BaseModel):
    __tablename__ = 'medicines'

    medicine_name = Column(String(20), nullable=False, unique=True)
    description = Column(String(100))
    slug = Column(String(50), nullable=False)
    price = Column(Double, nullable=False, default=0)
    amount = Column(Integer, default=0)
    image = Column(String(255))
    direction_for_use = Column(String(100))
    medicine_type_id = Column(BigInteger, ForeignKey('medicine_type.id'), nullable=False)
    medicine_unit_id = Column(BigInteger, ForeignKey('medicine_unit.id'), nullable=False)

    medical_bills = relationship('Prescription', backref='medicines', lazy=True)

    def __str__(self):
        return self.medicine_name

    @staticmethod
    def slugify(target, value, oldvalue, initiator):
        if value and (not target.slug or value != oldvalue):
            target.slug = slugify(value)


event.listen(Medicine.medicine_name, 'set', Medicine.slugify, retval=False)


class MedicineType(BaseModel):
    __tablename__ = 'medicine_type'

    type_of_medicine = Column(String(20), nullable=False, unique=True)

    medicines = relationship('Medicine', backref='medicine_type', lazy=True)

    def __str__(self):
        return self.type_of_medicine


class MedicineUnit(BaseModel):
    __tablename__ = 'medicine_unit'

    unit_name = Column(String(20), nullable=False, unique=True)

    medicines = relationship('Medicine', backref='medicine_unit', lazy=True)

    def __str__(self):
        return self.unit_name


class MedicalBill(BaseModel):
    __tablename__ = 'medical_bills'

    symptoms = Column(String(100))
    diagnostic = Column(String(100))
    is_pay = Column(Boolean, default=False)
    examination_date = Column(DateTime, nullable=False)
    patient_id = Column(BigInteger, ForeignKey('patients.id'), nullable=False)
    doctor_id = Column(BigInteger, ForeignKey('doctors.id'), nullable=False)
    packages_id = Column(BigInteger, ForeignKey('packages.id'), nullable=False)

    bill = relationship('Bill', backref='medical_bills', lazy=True, uselist=False)
    medicines = relationship('Prescription', backref='medical_bills', lazy=True)


class Prescription(BaseModel):
    __tablename__ = 'prescriptions'

    note = Column(String(100))
    amount = Column(Integer, nullable=False)
    medicine_id = Column(BigInteger, ForeignKey('medicines.id'), primary_key=True)
    medical_bill_id = Column(BigInteger, ForeignKey('medical_bills.id'), primary_key=True)


class Packages(BaseModel):
    __tablename__ = 'packages'

    packages_name = Column(String(20), nullable=False, unique=True)
    price = Column(Double, nullable=False, default=0)
    slug = Column(String(50), nullable=False)

    medical_bills = relationship('MedicalBill', backref='packages', lazy=True)

    def __str__(self):
        return self.packages_name

    @staticmethod
    def slugify(target, value, oldvalue, initiator):
        if value and (not target.slug or value != oldvalue):
            target.slug = slugify(value)


event.listen(Packages.packages_name, 'set', Packages.slugify, retval=False)

if __name__ == '__main__':
    with app.app_context():

        db.create_all()

        account_patient = Account(
            username="patient1",
            password=str(hashlib.md5("123456".strip().encode('utf-8')).hexdigest()),
            role=AccountRoleEnum.PATIENT,
            is_confirmed=True,
            confirmed_on=datetime.now()
        )
        account_cashier = Account(
            username="cashier1",
            password=str(hashlib.md5("123456".strip().encode('utf-8')).hexdigest()),
            role=AccountRoleEnum.STAFF,
            is_confirmed=True,
            confirmed_on=datetime.now()
        )
        account_nurse = Account(
            username="nurse1",
            password=str(hashlib.md5("123456".strip().encode('utf-8')).hexdigest()),
            role=AccountRoleEnum.NURSE,
            is_confirmed=True,
            confirmed_on=datetime.now()
        )
        account_doctor = Account(
            username="doctor1",
            password=str(hashlib.md5("123456".strip().encode('utf-8')).hexdigest()),
            role=AccountRoleEnum.DOCTOR,
            is_confirmed=True,
            confirmed_on=datetime.now()
        )
        account_admin = Account(
            username="admin1",
            password=str(hashlib.md5("123456".strip().encode('utf-8')).hexdigest()),
            role=AccountRoleEnum.ADMIN,
            is_confirmed=True,
            confirmed_on=datetime.now()
        )

        db.session.add_all([account_patient, account_cashier, account_nurse, account_doctor, account_admin])
        db.session.commit()

        user_patient = User(first_name="Patient1", last_name="", email="patient1@gmail.com",
                            account_id=account_patient.id)
        user_cashier = User(first_name="Cashier1", last_name="", email="cashier1@gmail.com",
                            account_id=account_cashier.id)
        user_nurse = User(first_name="Nurse1", last_name="", email="nurse1@gmail.com", account_id=account_nurse.id)
        user_doctor = User(first_name="Doctor1", last_name="", email="doctor1@gmail.com", account_id=account_doctor.id)
        user_admin = User(first_name="Admin1", last_name="", email="admin1@gmail.com", account_id=account_admin.id)
        db.session.add_all([user_patient, user_cashier, user_nurse, user_doctor, user_admin])
        db.session.commit()

        employee_cashier = Employee(id=user_cashier.id)
        employee_nurse = Employee(id=user_nurse.id)
        employee_doctor = Employee(id=user_doctor.id)
        employee_admin = Employee(id=user_admin.id)
        db.session.add_all([employee_cashier, employee_nurse, employee_doctor, employee_admin])
        db.session.commit()

        patient = Patient(id=user_patient.id)
        cashier = Cashier(id=employee_cashier.id)
        nurse = Nurse(id=employee_nurse.id, educational_attainment="educational_attainment")
        doctor = Doctor(id=employee_doctor.id, specialist="specialist", years_of_experience=5)
        admin = Administrator(id=employee_admin.id, inauguration_day=datetime.now())
        db.session.add_all([patient, cashier, nurse, doctor, admin])
        db.session.commit()

        # Thêm 3 loại đơn vị thuốc
        medicine_units = [
            MedicineUnit(unit_name="Viên"),
            MedicineUnit(unit_name="Chai"),
            MedicineUnit(unit_name="Vỹ")
        ]
        db.session.add_all(medicine_units)
        db.session.commit()

        # Thêm 3 loại thuốc
        medicine_types = [
            MedicineType(type_of_medicine="Painkiller"),
            MedicineType(type_of_medicine="Antibiotic"),
            MedicineType(type_of_medicine="Vitamins"),
            MedicineType(type_of_medicine="Paracetamol"),
            MedicineType(type_of_medicine="Ibuprofen"),
            MedicineType(type_of_medicine="Hydrocodone"),
            MedicineType(type_of_medicine="Oxycodone"),
            MedicineType(type_of_medicine="Vitamin C"),
            MedicineType(type_of_medicine="Vitamin D"),
            MedicineType(type_of_medicine="Multivitamins"),
            MedicineType(type_of_medicine="Zinc"),
        ]
        db.session.add_all(medicine_types)
        db.session.commit()

        # Thêm 10 loại thuốc
        medicines = [
            Medicine(medicine_name="Aspirin", description="Pain reliever", price=10.0, amount=100, medicine_type_id=1,
                     medicine_unit_id=1, slug="aspirin", image="https://res.cloudinary.com/duwdx2tgu/image/upload/v1735873561/thuoc2_eafbdl.jpg"),
            Medicine(medicine_name="Paracetamol", description="Pain reliever and fever reducer", price=5.0, amount=150,
                     medicine_type_id=1, medicine_unit_id=2, slug="paracetamol",
                     image="https://res.cloudinary.com/duwdx2tgu/image/upload/v1735873561/thuoc2_eafbdl.jpg"),
            Medicine(medicine_name="Ibuprofen", description="Pain and inflammation reducer", price=7.5, amount=80,
                     medicine_type_id=1, medicine_unit_id=3, slug="ibuprofen",
                     image="https://res.cloudinary.com/duwdx2tgu/image/upload/v1735873561/thuoc2_eafbdl.jpg"),
            Medicine(medicine_name="Amoxicillin", description="Antibiotic", price=20.0, amount=50, medicine_type_id=2,
                     medicine_unit_id=1, slug="amoxicillin", image="https://res.cloudinary.com/duwdx2tgu/image/upload/v1735873561/thuoc2_eafbdl.jpg"),
            Medicine(medicine_name="Ciprofloxacin", description="Antibiotic", price=25.0, amount=70, medicine_type_id=2,
                     medicine_unit_id=2, slug="ciprofloxacin", image="https://res.cloudinary.com/duwdx2tgu/image/upload/v1735873561/thuoc2_eafbdl.jpg"),
            Medicine(medicine_name="Metronidazole", description="Antibiotic", price=15.0, amount=120,
                     medicine_type_id=2, medicine_unit_id=3, slug="metronidazole",
                     image="https://res.cloudinary.com/duwdx2tgu/image/upload/v1735873561/thuoc2_eafbdl.jpg"),
            Medicine(medicine_name="Vitamin C", description="Immunity booster", price=3.5, amount=200,
                     medicine_type_id=3, medicine_unit_id=1, slug="vitamin-c",
                     image="https://res.cloudinary.com/duwdx2tgu/image/upload/v1735873561/thuoc2_eafbdl.jpg"),
            Medicine(medicine_name="Vitamin D", description="Bone health support", price=4.0, amount=180,
                     medicine_type_id=3, medicine_unit_id=2, slug="vitamin-d",
                     image="https://res.cloudinary.com/duwdx2tgu/image/upload/v1735873561/thuoc2_eafbdl.jpg"),
            Medicine(medicine_name="Multivitamins", description="Daily vitamins", price=12.0, amount=150,
                     medicine_type_id=3, medicine_unit_id=3, slug="multivitamins",
                     image="https://res.cloudinary.com/duwdx2tgu/image/upload/v1735873561/thuoc2_eafbdl.jpg"),
            Medicine(medicine_name="Zinc", description="Immune system support", price=8.0, amount=100,
                     medicine_type_id=3, medicine_unit_id=1, slug="zinc", image="https://console.cloudinary.com/console/c-b6628cf3a164deb34140de11dd1fb5/media_library/homepage/asset/7583a2d052000c1f5c25368fe2726d98/manage?context=manage"),
            Medicine(medicine_name="Lisinopril", description="Blood pressure medication", price=10.5, amount=90,
                     medicine_type_id=2, medicine_unit_id=1, slug="lisinopril",
                     image="https://console.cloudinary.com/console/c-b6628cf3a164deb34140de11dd1fb5/media_library/homepage/asset/7583a2d052000c1f5c25368fe2726d98/manage?context=manage"),
            Medicine(medicine_name="Prednisone", description="Anti-inflammatory", price=15.0, amount=60,
                     medicine_type_id=2, medicine_unit_id=2, slug="prednisone",
                     image="https://console.cloudinary.com/console/c-b6628cf3a164deb34140de11dd1fb5/media_library/homepage/asset/7583a2d052000c1f5c25368fe2726d98/manage?context=manage"),
            Medicine(medicine_name="Levothyroxine", description="Thyroid hormone replacement", price=18.0, amount=110,
                     medicine_type_id=2, medicine_unit_id=3, slug="levothyroxine",
                     image="https://example.com/images/levothyroxine.jpg"),
            Medicine(medicine_name="Metformin", description="Diabetes medication", price=9.5, amount=150,
                     medicine_type_id=2, medicine_unit_id=1, slug="metformin",
                     image="https://example.com/images/metformin.jpg"),
            Medicine(medicine_name="Losartan", description="Blood pressure medication", price=13.0, amount=130,
                     medicine_type_id=2, medicine_unit_id=2, slug="losartan",
                     image="https://example.com/images/losartan.jpg"),
            Medicine(medicine_name="Cetirizine", description="Antihistamine for allergies", price=6.0, amount=200,
                     medicine_type_id=1, medicine_unit_id=1, slug="cetirizine",
                     image="https://example.com/images/cetirizine.jpg"),
            Medicine(medicine_name="Diphenhydramine", description="Antihistamine", price=4.5, amount=170,
                     medicine_type_id=1, medicine_unit_id=2, slug="diphenhydramine",
                     image="https://example.com/images/diphenhydramine.jpg"),
            Medicine(medicine_name="Alprazolam", description="Anxiety medication", price=14.0, amount=75,
                     medicine_type_id=1, medicine_unit_id=3, slug="alprazolam",
                     image="https://example.com/images/alprazolam.jpg"),
            Medicine(medicine_name="Furosemide", description="Diuretic", price=7.0, amount=100, medicine_type_id=2,
                     medicine_unit_id=1, slug="furosemide", image="https://example.com/images/furosemide.jpg"),
            Medicine(medicine_name="Hydrochlorothiazide", description="Diuretic for high blood pressure", price=6.5,
                     amount=85, medicine_type_id=2, medicine_unit_id=2, slug="hydrochlorothiazide",
                     image="https://example.com/images/hydrochlorothiazide.jpg"),
            Medicine(medicine_name="Clonazepam", description="Anxiolytic for seizures", price=18.5, amount=60,
                     medicine_type_id=1, medicine_unit_id=3, slug="clonazepam",
                     image="https://example.com/images/clonazepam.jpg"),
            Medicine(medicine_name="Amlodipine", description="Calcium channel blocker for high blood pressure",
                     price=10.0, amount=100, medicine_type_id=2, medicine_unit_id=1, slug="amlodipine",
                     image="https://example.com/images/amlodipine.jpg"),
            Medicine(medicine_name="Gabapentin", description="Anticonvulsant", price=12.0, amount=95,
                     medicine_type_id=1, medicine_unit_id=2, slug="gabapentin",
                     image="https://example.com/images/gabapentin.jpg"),
            Medicine(medicine_name="Amiodarone", description="Antiarrhythmic medication", price=30.0, amount=40,
                     medicine_type_id=2, medicine_unit_id=3, slug="amiodarone",
                     image="https://example.com/images/amiodarone.jpg"),
            Medicine(medicine_name="Ranitidine", description="Antacid", price=5.0, amount=120, medicine_type_id=1,
                     medicine_unit_id=1, slug="ranitidine", image="https://example.com/images/ranitidine.jpg"),
            Medicine(medicine_name="Pantoprazole", description="Proton pump inhibitor", price=8.0, amount=80,
                     medicine_type_id=1, medicine_unit_id=2, slug="pantoprazole",
                     image="https://example.com/images/pantoprazole.jpg"),
            Medicine(medicine_name="Loratadine", description="Antihistamine", price=3.0, amount=150, medicine_type_id=1,
                     medicine_unit_id=3, slug="loratadine", image="https://example.com/images/loratadine.jpg"),
            Medicine(medicine_name="Ondansetron", description="Anti-nausea medication", price=10.0, amount=100,
                     medicine_type_id=1, medicine_unit_id=1, slug="ondansetron",
                     image="https://example.com/images/ondansetron.jpg"),
            Medicine(medicine_name="Hydrocodone", description="Pain reliever", price=20.0, amount=50,
                     medicine_type_id=1, medicine_unit_id=2, slug="hydrocodone",
                     image="https://example.com/images/hydrocodone.jpg"),
            Medicine(medicine_name="Oxycodone", description="Pain reliever", price=18.0, amount=60, medicine_type_id=1,
                     medicine_unit_id=3, slug="oxycodone", image="https://example.com/images/oxycodone.jpg"),
            Medicine(medicine_name="Sertraline", description="Antidepressant", price=22.0, amount=120,
                     medicine_type_id=1, medicine_unit_id=1, slug="sertraline",
                     image="https://example.com/images/sertraline.jpg"),
            Medicine(medicine_name="Venlafaxine", description="Antidepressant", price=24.0, amount=130,
                     medicine_type_id=1, medicine_unit_id=2, slug="venlafaxine",
                     image="https://example.com/images/venlafaxine.jpg"),
            Medicine(medicine_name="Diazepam", description="Anxiolytic", price=16.0, amount=75, medicine_type_id=1,
                     medicine_unit_id=3, slug="diazepam", image="https://example.com/images/diazepam.jpg"),
        ]
        db.session.add_all(medicines)
        db.session.commit()
