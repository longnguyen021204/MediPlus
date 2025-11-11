import os
from ClinicManagement.src import app, views, fetcher

# ---- HEADER ----#
app.add_url_rule('/', 'index', views.index)
app.add_url_rule('/about', 'about', views.about)
app.add_url_rule('/medicine', 'medicine', views.medicine)
app.add_url_rule('/notification', 'notification', views.notification)
app.add_url_rule('/authentication', 'authentication', views.authentication)
app.add_url_rule('/contact', 'contact', views.contact)
app.add_url_rule('/blog', 'blog', views.blog)
# --------------------------------------------------------------------------#

# ---- PAYMENT ----#
app.add_url_rule('/pay', 'pay', views.pay)
app.add_url_rule('/api/cart', 'cart', views.add_to_cart, methods=['POST'])
app.add_url_rule('/api/cart/<medicine_id>', 'update-cart', views.update_cart, methods=['put'])
app.add_url_rule('/api/cart/<medicine_id>', 'delete-cart', views.delete_cart, methods=['delete'])

with app.app_context():
    app.add_url_rule('/create-payment-link', 'payment', views.create_payment, methods=['POST'])
# --------------------------------------------------------------------------#



# ---- AUTHENTICATION ----#
app.add_url_rule('/authentication/signout', 'signout', views.signout)
app.add_url_rule('/authentication/signup', 'signup', views.signup, methods=['GET', 'POST'])
app.add_url_rule('/authentication/signin', 'signin', views.signin, methods=['GET', 'POST'])

app.add_url_rule('/login/google', 'google-signin', views.google_login, methods=['GET', 'POST'])


app.add_url_rule('/authentication/forgot-password',
                 'forgot_password',
                 views.forgot_password,
                 methods=['GET', 'POST'])
app.add_url_rule('/authentication/reset-with-token/<token>',
                 'reset_with_token',
                 views.reset_with_token,
                 methods=['POST'])
# --------------------------------------------------------------------------#


# ---- USER ----#
app.add_url_rule('/user/appointment', 'appointment', views.appointment, methods=['GET', 'POST'])
app.add_url_rule('/user/account-settings/<slug>',
                 'account_settings',
                 views.account_settings, methods=['GET', 'POST'])
app.add_url_rule('/user/profile-settings/<slug>',
                 'profile_settings',
                 views.profile_settings, methods=['GET', 'POST'])
# --------------------------------------------------------------------------#

# ---- Employee ----#
app.add_url_rule('/employee/account-settings/<slug>', 'account_settings', views.account_settings,
                 methods=['GET', 'POST'])
app.add_url_rule('/employee/profile-settings/<slug>', 'profile_settings', views.profile_settings,
                 methods=['GET', 'POST'])
app.add_url_rule('/employee', 'employee', views.employee)
app.add_url_rule('/employee/nurse', 'employee_nurse', views.employee_nurse, methods=['GET', 'POST'])
app.add_url_rule('/employee/doctor', 'employee_doctor', views.employee_doctor, methods=['GET', 'POST'])
app.add_url_rule('/employee/cashier', 'employee_cashier', views.employee_cashier, methods=['GET', 'POST'])
app.add_url_rule('/admin', 'admin', views.admin_login, methods=['GET', 'POST'])
app.add_url_rule('/admin/medicine/new', 'admin_medicine_new', views.create_medicine, methods=['POST'])
# --------------------------------------------------------------------------#

# ---- MAIL ----#
app.add_url_rule('/mail/confirm/<token>', 'confirm_email', views.confirm_email)
app.add_url_rule('/mail/resend', 'resend_confirmation', views.resend_confirmation)
app.add_url_rule('/mail/password-reset/<token>', 'password_reset', views.password_reset)
# --------------------------------------------------------------------------#

# ---- API ---- #
app.add_url_rule('/api/employee/doctor/load-packages',
                 'load_packages',
                 fetcher.load_packages_list,
                 methods=['POST'])
app.add_url_rule('/api/employee/doctor/load-medicine',
                 'load_medicine',
                 fetcher.load_medicines_list,
                 methods=['POST'])
app.add_url_rule('/api/authentication/check-signin-infor',
                 'check_signin_infor',
                 fetcher.check_signin_infor,
                 methods=['POST'])
app.add_url_rule('/api/authentication/check-signup-infor',
                 'check_signup_infor',
                 fetcher.check_signup_infor,
                 methods=['POST'])
app.add_url_rule('/api/authentication/check-profile-infor',
                 'check_profile_infor',
                 fetcher.check_profile_infor,
                 methods=['POST'])
app.add_url_rule('/api/authentication/check-account-exists',
                 'check_account_exists',
                 fetcher.check_account_exists,
                 methods=['POST'])
app.add_url_rule('/api/appointment/check-appointment-availability',
                 'check_appointment_availability',
                 fetcher.check_appointment_availability,
                 methods=['POST'])
app.add_url_rule(
    '/api/authentication/load-chart-stats-medicine-by-month',
    'load_chart_stats_medicine_by_month',
    fetcher.load_chart_stats_medicine_by_month,
    methods=['POST']
)
app.add_url_rule(
    '/api/employee/doctor/load-medicine-by-medical-bill-id',
    'load_medicines_list_by_medical_bill_id',
    fetcher.load_medicines_list_by_medical_bill_id,
    methods=['POST']
)
app.add_url_rule(
    '/api/authentication/load-examination-schedule-list-by-date',
    'load_examination_schedule_list_by_date',
    fetcher.load_examination_schedule_list_by_date,
    methods=['POST']
)



if __name__ == '__main__':

    from ClinicManagement.src import admin
    app.run(debug=True, host='0.0.0.0', port=5000)
