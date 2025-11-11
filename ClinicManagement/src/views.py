import json
import os
import random
from datetime import datetime
from http.client import responses

from authlib.integrations.flask_oauth2 import requests
from flask import Flask, render_template, request, redirect, url_for, flash, get_flashed_messages, session, jsonify
from flask_login import (
    login_required,
    current_user,
    login_user,
    logout_user,
    LoginManager)

login_manager = LoginManager()

# from src.services import send_email
from itsdangerous import URLSafeTimedSerializer
from payos import PaymentData
from flask_dance.contrib.google import make_google_blueprint, google
import requests
from ClinicManagement.src import app, payOS, db, login, utils, services, oauth, flow, client
from ClinicManagement.src.decorators import logout_required, check_is_confirmed, employee_login_required, \
    check_role, admin_login_required, user_login_required
from ClinicManagement.src.models import AccountRoleEnum
from ClinicManagement.src.services import send_email


def generate_token(email):
    serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    return serializer.dumps(email, salt=app.config['SECURITY_PASSWORD_SALT'])


def confirm_token(token, expiration=86400):
    serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    try:
        email = serializer.loads(token, salt=app.config['SECURITY_PASSWORD_SALT'], max_age=expiration)
        return email
    except Exception:
        return False


# --------------------RENDER FUNCTIONS-------------------- #
@app.context_processor
def common_response():
    return {
        'default_date': datetime.now().strftime('%Y-%m'),
        'cart': utils.cart_stats(session.get(app.config['CART_KEY']))
    }


def index():
    if request.method.__eq__('GET'):
        status = request.args.get('status')
        is_cancel = request.args.get('cancel')

        if is_cancel:
            flash('Payment failed!', 'danger')
            return redirect(url_for('notification'))

    return render_template(template_name_or_list='index.html')


def about():
    return render_template(template_name_or_list='about.html')


def contact():
    return render_template(template_name_or_list='contact.html')


def blog():
    return render_template(template_name_or_list='blog-single.html')


def medicine():
    medicines_list = services.get_medicines_list()
    return render_template(template_name_or_list='customer/medicine.html', medicines=medicines_list)


def notification():
    if not get_flashed_messages():
        return redirect(url_for('index'))
    return render_template(template_name_or_list='noti.html')


@employee_login_required
def employee():
    return render_template(template_name_or_list='employee/employee_home.html')


@logout_required
def authentication():
    return render_template(template_name_or_list='authentication.html')


@logout_required
def password_reset(token):
    return render_template(template_name_or_list='customer/password_reset.html', token=token)


# --------------------AUTHENTICATION-------------------- #
@login.user_loader
def account_load(account_id):
    return services.get_account_by_id(account_id)


def enum_to_string(role):
    return role.name

@login_manager.user_loader
def load_user(user_id):
    return services.get_user_by_id(user_id)

def get_google_provider_cfg():
    return requests.get(os.environ.get("GOOGLE_DISCOVERY_URL")).json()


def google_login():
    google_provider_cfg = get_google_provider_cfg()
    authorization_endpoint = google_provider_cfg["authorization_endpoint"]

    redirect_url = request.base_url + "/gCallback"  # Lưu giá trị vào biến mới

    # scopes that let you retrieve user's profile from Google
    request_uri = client.prepare_request_uri(
        authorization_endpoint,
        redirect_uri = request.base_url + "/gCallback",
        scope=["openid", "email", "profile"],
    )
    return redirect(request_uri)

@app.route('/login/google/gCallback')
def callback():
    code = request.args.get("code")
    google_provider_cfg = get_google_provider_cfg()
    token_endpoint = google_provider_cfg["token_endpoint"]

    token_url, headers, body = client.prepare_token_request(
        token_endpoint,
        authorization_response=request.url,
        redirect_url=request.base_url,
        code=code
    )
    token_response = requests.post(
        token_url,
        headers=headers,
        data=body,
        auth=(
            os.environ.get("GOOGLE_CLIENT_ID"),
            os.environ.get("GOOGLE_CLIENT_SECRET"),),
    )

    # Parse the tokens!
    client.parse_request_body_response(json.dumps(token_response.json()))
    userinfo_endpoint = google_provider_cfg["userinfo_endpoint"]
    uri, headers, body = client.add_token(userinfo_endpoint)
    userinfo_response = requests.get(uri, headers=headers, data=body)

    print(f"User: {userinfo_response.json()}")

    if userinfo_response.json().get("email_verified"):
        unique_id = userinfo_response.json()["sub"]
        users_email = userinfo_response.json()["email"]
        picture = userinfo_response.json()["picture"]
        users_name = userinfo_response.json()["given_name"]
    else:
        return "User email not available or not verified by Google.", 400

    user = services.get_user_by_email(users_email)

    if not user:
        account = services.create_account(users_email, unique_id)
        new_user = services.create_user(users_name,"",users_email,account.id)
        services.create_patient(patient_id = new_user.id)
        token = generate_token(users_email)
        subject = 'Please confirm your email'
        confirm_url = url_for('confirm_email', token=token, _external=True)
        html = render_template('mail/confirm_email.html', confirm_url=confirm_url)
        send_email(to=user.email, subject=subject, template=html)

        login_user(account, force=True)
        return redirect(url_for("index"))
    else:
        account = services.get_account_by_email(users_email)
        login_user(account, force=True)
        return redirect(url_for("index"))



@logout_required
def signin():
    msg = ""
    if request.method.__eq__('POST'):
        next_url = request.form.get('next')
        username_signin = request.form.get('username_signin')
        password_signin = request.form.get('password_signin')

        account = services.authenticate(username=username_signin, password=password_signin)

        # login_user(account)
        # return redirect('/' if next_url is None else next_url)

        if account:
            login_user(account)
            return redirect('/' if next_url is None else next_url)
        else:
            msg = "Username or password is incorrect!"
    return render_template(template_name_or_list='authentication.html', msg=msg)


@login_required
def signout():
    logout_user()
    return redirect(url_for('index'))


@logout_required
def signup():
    signup_msg = ""
    if request.method.__eq__('POST'):
        username = request.form.get('username_signup')
        password = request.form.get('password_signup')
        first_name = request.form.get('firstname_signup')
        last_name = request.form.get('lastname_signup')
        email = request.form.get('email_signup')

        if services.get_account_by_username(username):
            flash('Username has been used!', 'warning')
            return redirect(url_for('notification'))

        if not services.get_account_by_email(email):
            account = services.create_account(username=username, password=password)
            user = services.create_user(first_name=first_name, last_name=last_name, email=email, account_id=account.id)
            services.create_patient(patient_id=user.id)

            token = generate_token(user.email)
            subject = 'Please confirm your email'
            confirm_url = url_for('confirm_email', token=token, _external=True)
            html = render_template('mail/confirm_email.html', confirm_url=confirm_url)
            send_email(to=user.email, subject=subject, template=html)
            login_user(account)

            flash('A confirmation email has been sent via email.', 'success')
            return redirect(url_for('notification'))
        else:
            flash('Email has been used!', 'danger')
            return redirect(url_for('notification'))

@logout_required
def forgot_password():
    if request.method.__eq__('POST'):
        email = request.form.get('email')

        subject = "Password reset requested"
        token = generate_token(email)
        recovery_url = url_for('password_reset', token=token, _external=True)
        html = render_template('mail/password_reset_email.html', recovery_url=recovery_url)
        send_email(to=email, subject=subject, template=html)

        flash('The reset request has been sent to via email.', 'success')
        return redirect(url_for('notification'))


@logout_required
def reset_with_token(token):
    if request.method.__eq__('POST'):
        email = confirm_token(token)
        user = services.get_user_by_email(email=email)

        if user.email != email:
            flash('The request link is invalid or has expired.', 'danger')
        else:
            new_password = request.form.get('new_password')

            services.update_account_password(account_id=user.account_id, new_password=new_password)
            flash('Password updated', 'success')

        return redirect(url_for('notification'))


# --------------------CUSTOMER FUNCTIONS-------------------- #
@user_login_required
@check_is_confirmed
def appointment():
    if current_user.role != AccountRoleEnum.PATIENT:
        flash('You are not a patient', 'danger')
        return redirect(url_for('notification'))
    if request.method.__eq__('POST'):
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        dob = request.form.get('dob')
        gender = request.form.get('gender')
        email = request.form.get('email')
        phone_number = request.form.get('phone_number')
        address = request.form.get('address')
        day_of_exam = request.form.get('day_of_exam')
        time_of_exam = request.form.get('time_of_exam')

        day_of_birth = datetime.strptime(dob, '%Y-%m-%d').date()
        date_obj = datetime.strptime(day_of_exam, '%Y-%m-%d').date()
        time_obj = datetime.strptime(time_of_exam, '%H:%M').time()
        combined_datetime = datetime.combine(date_obj, time_obj)

        if day_of_birth > datetime.today().date() or date_obj < datetime.today().date():
            flash(
                'Cannot create an appointment!',
                'danger')
            return redirect(url_for('notification'))
        else:
            examination_schedule = services.create_examination_schedule(
                patient_id=current_user.user.id,
                examination_date=combined_datetime,
                first_name=first_name,
                last_name=last_name,
                dob=day_of_birth,
                gender=gender,
                email=email,
                phone_number=phone_number,
                address=address)

            print(examination_schedule.examination_date, examination_schedule.status)

            flash(
                'Successfully create an appointment, please wait for confirmation to be sent via email',
                'success')
            return redirect(url_for('notification'))

    return render_template(template_name_or_list='appointment.html')


@login_required
@check_is_confirmed
def profile_settings(slug):
    if request.method.__eq__('POST'):
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        dob = request.form.get('dob')
        gender = request.form.get('gender')
        email = request.form.get('email')
        phone_number = request.form.get('phone_number')
        address = request.form.get('address')
        insurance_id = request.form.get('insurance_id')
        avatar = request.files.get('avatar')

        services.update_profile_user(
            user = current_user,
            user_id=current_user.user.id,
            first_name=first_name,
            last_name=last_name,
            dob=dob,
            gender=gender,
            email=email,
            phone_number=phone_number,
            address=address,
            insurance_id=insurance_id,
            avatar=avatar)
        flash('Saved successfully.', 'success')

    role = enum_to_string(current_user.role).lower()
    if role != AccountRoleEnum.PATIENT:
        return render_template(template_name_or_list='employee/profile_settings.html')


@login_required
@check_is_confirmed
def account_settings(slug):
    role = enum_to_string(current_user.role).lower()
    if role != AccountRoleEnum.PATIENT:
        return render_template(template_name_or_list='customer/account_settings.html')


# --------------------EMPLOYEE-------------------- #
@employee_login_required
@check_is_confirmed
@check_role(AccountRoleEnum.NURSE)
def employee_nurse():
    if request.method.__eq__('POST'):
        day_of_exam = request.form.get('day_of_exam')
        schedules = request.form.getlist('examination_id')
        services.create_examination_list(
            examination_date=day_of_exam,
            nurse_id=current_user.user.employee.nurse.id,
            examination_schedule_id_list=schedules
        )



        flash('Create an examination list and send notifications to patients successfully', 'success')
        return redirect(url_for("employee_nurse"))

    examination_schedule_list = services.get_examination_schedules_list()

    return render_template(template_name_or_list="employee/nurse.html",
                           examination_schedule_list=examination_schedule_list)


@employee_login_required
@check_is_confirmed
@check_role(AccountRoleEnum.DOCTOR)
def employee_doctor():
    if request.method.__eq__('POST'):
        examination_date = request.form.get('day_of_exam')
        patient_id = int(request.form.get('patient_id'))
        packages_id = request.form.get('packages_id')
        symptoms = request.form.get('symptoms')
        diagnostic = request.form.get('diagnostic')
        medicine_amount = request.form.getlist('amount')
        medicine_id_list = request.form.getlist('medicine_id')

        medical_bill = services.create_medical_bill(
            examination_date=examination_date,
            patient_id=patient_id,
            doctor_id=current_user.user.employee.doctor.id,
            packages_id=packages_id,
            symptoms=symptoms,
            diagnostic=diagnostic,
            amount=medicine_amount,
            medicine_id_list=medicine_id_list
        )

        flash('Successfully create medical examination notes for patients', 'success')
        return redirect(url_for('employee_doctor'))

    medical_bills_list = services.get_medical_bills_list()
    # patients_list = services.get_patients_list()
    medicine_list = services.get_medicines_list()
    packages_list = services.get_packages_list()

    patients_list = services.get_accepted_examination_schedules_list_by_date(datetime.today().date())

    return render_template(template_name_or_list='employee/doctor.html',
                           medical_bills_list=medical_bills_list,
                           patients_list=patients_list,
                           medicine_list=medicine_list,
                           packages_list=packages_list)


@employee_login_required
@check_is_confirmed
@check_role(AccountRoleEnum.STAFF)
def employee_cashier():
    if request.method == 'POST':
        patient_id = request.form.get('patient_id')
        examination_date = request.form.get('examination_date')
        pre_examination = request.form.get('pre_examination')
        medicine_money = request.form.get('medicine_money')
        total_price = request.form.get('total_price')
        medical_bill_id = request.form.get('medical_bill_id')

        if request.form.get('is_pay') == 0:
            return redirect(url_for('payment'))
        else:
            bill = services.create_bill(
                patient_id=patient_id,
                examination_date=examination_date,
                pre_examination=pre_examination,
                medicine_money=medicine_money,
                total_price=total_price,
                medical_bill_id=medical_bill_id,
                cashier_id=current_user.user.employee.cashier.id
            )
            flash('Invoice issued successfully', 'success')
            return redirect(url_for('employee_cashier'))

    bill_list = services.get_bill_list()
    medical_bills_list = services.get_medical_bills_list()

    return render_template(template_name_or_list='employee/cashier.html',
                           bill_list=bill_list,
                           medical_bills_list=medical_bills_list)




# --------------------ADMIN-------------------- #
def create_medicine():
    medicine_name = request.form.get('medicine_name')
    description = request.form.get('description')
    price = request.form.get('price')
    amount = request.form.get('amount')
    image = request.files.get('image')
    direction_for_use = request.form.get('direction_for_use')
    medicine_type_id = request.form.get('medicine_type')
    medicine_unit_id = request.form.get('medicine_unit')

    try:
        new_medicine = services.create_medicine(
            medicine_name=medicine_name,
            description=description,
            price=price,
            amount=amount,
            image=image,
            direction_for_use=direction_for_use,
            medicine_type_id=medicine_type_id,
            medicine_unit_id=medicine_unit_id
        )

        flash("Create new medicine successfully!")
    except:
        flash("Create new medicine failed!", "error")
    return redirect("/admin/medicine/")


@admin_login_required
def admin_login():
    return redirect("/admin/")






# --------------------VERIFY EMAIL-------------------- #
@login_required
def confirm_email(token):
    if current_user.is_authenticated and current_user.is_confirmed:
        flash('Account already confirmed.', 'success')
        return redirect(url_for('index'))

    email = confirm_token(token)
    user = services.get_user_by_email(email=current_user.user.email)

    if user.email != email:
        flash('The confirmation link is invalid or has expired.', 'danger')
        return redirect(url_for('notification'))

    account = services.get_account_by_id(account_id=user.account_id)

    account.is_confirmed = True
    account.confirmed_on = datetime.now()

    db.session.add(account)
    db.session.commit()

    flash('You have confirmed your account. Thanks!', 'success')

    return redirect(url_for('notification'))


@login_required
def resend_confirmation():
    if current_user.is_confirmed:
        flash('Your account has already been confirmed.', 'success')
        return redirect(url_for('index'))

    token = generate_token(current_user.user.email)
    confirm_url = url_for('confirm_email', token=token, _external=True)
    html = render_template('mail/confirm_email.html', confirm_url=confirm_url)
    subject = 'Please confirm your email'
    send_email(current_user.user.email, subject, html)

    flash('A new confirmation email has been sent.', 'success')
    return redirect(url_for('notification'))


# -------------------- PAYMENT -------------------- #
@user_login_required
def pay():
    return render_template(template_name_or_list='pay.html')

def add_to_cart():
    data = request.json
    id = str(data['id'])

    key = app.config['CART_KEY']  # 'cart'
    cart = session[key] if key in session else {}

    if id in cart:
        cart[id]['quantity'] += 1
    else:
        name = data['name']
        type = data['type']
        image = data['image']
        des = data['des']
        price = data['price']

        cart[id] = {
            "id": id,
            "name": name,
            "type": type,
            "image": image,
            "des": des,
            "price": price,
            "quantity": 1
        }
    session[key] = cart

    return jsonify(utils.cart_stats(cart=cart))


def update_cart(medicine_id):
    key = app.config['CART_KEY']  # 'cart'
    cart = session.get(key)

    if cart and medicine_id in cart:
        quantity = request.json['quantity']
        cart[medicine_id]['quantity'] = int(request.json['quantity'])

    session[key] = cart

    return jsonify(utils.cart_stats(cart=cart))


def delete_cart(medicine_id):
    key = app.config['CART_KEY']  # 'cart'
    cart = session.get(key)

    if cart and medicine_id in cart:
        del cart[medicine_id]

    session[key] = cart

    return jsonify(utils.cart_stats(cart=cart))


def create_payment():
    domain = "http://127.0.0.1:5000"
    try:
        # Lấy số tiền từ yêu cầu
        request_data = request.get_json()
        amount = request_data.get('amount', None)

        if not amount or amount <= 0:
            return jsonify({"error": "Invalid amount"}), 400

        paymentData = PaymentData(
            orderCode=random.randint(1000, 99999),
            amount=amount,
            description="",
            cancelUrl=f"{domain}",
            returnUrl=f"{domain}",
        )
        payosCreatePayment = payOS.createPaymentLink(paymentData)
        # return jsonify(payosCreatePayment.to_json())

    except Exception as e:
        app.logger.error(f"Error in create_payment: {e}")
        return jsonify(error=str(e)), 403
    return jsonify(payosCreatePayment)