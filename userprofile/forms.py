
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import *





class UserLoginForm(AuthenticationForm):
    username = forms.CharField(widget= forms.TextInput(attrs={'placeholder':'Login', 'class': 'material-input'}))
    password = forms.CharField(widget= forms.PasswordInput(attrs={'placeholder':'Пароль', 'class': 'material-input'}))
