from django import forms
from django.contrib.auth.forms import PasswordChangeForm

class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'material-input', }),
       
    )
    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'material-input', 'oninput':'validatePassword()', 'id':'new_password1'}),
    
    )
    new_password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'material-input','oninput':'validatePassword()', 'id':'new_password2'}),
        
    )