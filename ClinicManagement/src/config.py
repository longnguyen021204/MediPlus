import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Auth:
    CLIENT_SECRET= os.environ.get('GOOGLE_CLIENT_SECRET')
    CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID')

    REDIRECT_URI = "http://127.0.0.1:5000/gCallback"

    AUTH_URI = 'https://accounts.google.com/o/oauth2/auth'
    TOKEN_URI = 'https://accounts.google.com/o/oauth2/token'
    USER_INFO = 'https://www.googleapis.com/userinfo/v2/me'

class Config:
    APP_NAME = "CLINIC MEDIPLUS"
    SECRET_KEY = os.environ.get("SECRET_KEY")
