import os
import pathlib
import cloudinary
from dotenv import load_dotenv
from flask import Flask
from flask_login import LoginManager
from flask_mail import Mail
from flask_sqlalchemy import SQLAlchemy
from itsdangerous import URLSafeTimedSerializer
from oauthlib.oauth2 import WebApplicationClient
from payos import PayOS

from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests as google_auth_requests

from authlib.integrations.flask_client import OAuth

app = Flask(__name__)

load_dotenv()

payOS = PayOS(client_id=os.environ.get('PAYOS_CLIENT_ID'),
              api_key=os.environ.get('PAYOS_API_KEY'),
              checksum_key=os.environ.get('PAYOS_CHECKSUM_KEY')
              )

app.config['GOOGLE_CLIENT_ID'] = os.environ.get('GOOGLE_CLIENT_ID')
app.config['GOOGLE_CLIENT_SECRET'] = os.environ.get('GOOGLE_CLIENT_SECRET')



OAUTHLIB_INSECURE_TRANSPORT=1
oauth = OAuth(app)
google = oauth.register(
    "google",
    client_id=app.config["GOOGLE_CLIENT_ID"],
    client_secret=app.config["GOOGLE_CLIENT_SECRET"],
    access_token_url='https://accounts.google.com/o/oauth2/token',
    access_token_params=None,
    authorize_url='https://accounts.google.com/o/oauth2/auth',
    authorize_params=None,
    api_base_url='https://www.googleapis.com/oauth2/v1/',
    client_kwargs={"scopes": "openid email profile"},
    server_metadata_url = 'https://accounts.google.com/.well-known/openid-configuration',
    jwks_uri = "https://www.googleapis.com/oauth2/v3/certs"
)
secret_file = os.path.join(pathlib.Path(__file__).parent, 'client_secret.json')

client = WebApplicationClient(os.environ.get('GOOGLE_CLIENT_ID'))

flow = Flow.from_client_secrets_file(
    client_secrets_file=secret_file,
    scopes = ["https://www.googleapis.com/auth/userinfo.email",
            "https://www.googleapis.com/auth/userinfo.profile",
            "openid",],
    redirect_uri='http://127.0.0.1:5000/gCallback'
)


app.config['SECRET_KEY'] = '1HV98N4L#&UNg?:E;82{Ef@Bftfpl9eC#DtTP~oJ"Pufpi|V)2&}_aqM/g?Pbp2'
app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://root:admin123@localhost/clinic?charset=utf8mb4"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = True
app.config['CART_KEY'] = 'cart'

# Thêm cấu hình email
app.config['MAIL_SERVER'] = 'smtp.gmail.com'  # Sử dụng Gmail hoặc thay thế bằng SMTP server khác
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'lev160804clone@gmail.com'  # Thay bằng email của bạn
app.config['MAIL_PASSWORD'] = 'ztjl xqir sfdv hgnb'  # Thay bằng mật khẩu email hoặc App Password
app.config['MAIL_DEFAULT_SENDER'] = 'lev160804clone@gmail.com'
app.config["SECURITY_PASSWORD_SALT"] = "fkslkfsdlkfnsdfnsfd"

# Giới hạn bệnh nhân
app.config['MAX_PATIENTS_PER_DAY'] = 50
app.config["CURRENT_YEAR"] = 2025
# Serializer để tạo token an toàn
serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.init_app(app=app)
login.login_view = "authentication"
login.session_protection = "strong"
mail = Mail(app=app)

os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

cloudinary.config(
    cloud_name="duwdx2tgu",
    api_key="646743949231237",
    api_secret="jbac0w3FuckWA57tHsMH45ljksA"
)
