from django import forms
from django.contrib.auth.forms import AuthenticationForm , UserCreationForm, UserChangeForm

from user.models import User

class UserLoginForm(AuthenticationForm):
  username = forms.CharField(widget=forms.TextInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'Ulanyjy ady'}))
  password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'Açar sözi'}))

  error_messages = {
      'invalid_login': "Ulanyjy ady ýa-da açar sözi nädogry.",
      'inactive': "Bu hasap işjeň däl.",
  }

  def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key, value in self.error_messages.items():
            self.fields['username'].error_messages[key] = value

  class Meta:
    model = User
    fields = ['username', 'password']


class UserRegisterForm(UserCreationForm):
  username = forms.CharField(widget=forms.TextInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'Ulanyjy ady'}))
  email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'Email'}))
  password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'Açar sözi'}))
  password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'Açar sözi (tassykla)'}))

  error_messages = {
      'password_mismatch': "Açar sözleri gabat gelmeýär.",
  }

  def __init__(self, *args, **kwargs):
      super().__init__(*args, **kwargs)
      # Override username validation error
      self.fields['username'].error_messages['unique'] = "Bu ulanyjy ady eýýäm ulanylýar."

  class Meta:
    model = User
    fields = ['username', 'email']


class ProfileForm(forms.ModelForm):
  first_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'At'}))
  last_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'luxury-input-underlined', 'placeholder': 'Familiýa'}))
  username = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'luxury-input-underlined'}))
  email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={'class': 'luxury-input-underlined'}))

  class Meta:
    model = User
    fields = ['first_name', 'last_name', 'username', 'email']

