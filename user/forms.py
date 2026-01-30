from django import forms
from django.contrib.auth.forms import AuthenticationForm , UserCreationForm, UserChangeForm

from user.models import User

class UserLoginForm(AuthenticationForm):
  username = forms.CharField()
  password = forms.CharField()

  class Meta:
    model = User
    fields = ['username', 'password']


class UserRegisterForm(UserCreationForm):
  username = forms.CharField()
  email = forms.EmailField()
  password1 = forms.CharField()
  password2 = forms.CharField()

  class Meta:
    model = User
    fields = ['username', 'email', 'password1', 'password2']

class ProfileForm(forms.ModelForm):
  first_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'At'}))
  last_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'Familiýa'}))
  username = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'luxury-input-underlined'}))
  email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={'class': 'luxury-input-underlined'}))

  class Meta:
    model = User
    fields = ['first_name', 'last_name', 'username', 'email']

