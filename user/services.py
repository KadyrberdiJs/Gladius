from typing import Optional
from .models import User

def register_user(*, username: str, password: str, first_name: str = '', last_name: str = '', phone_number: str = '', email: str = '') -> User:
    user = User.objects.create_user(
        username=username,
        password=password,
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone_number=phone_number,
    )
    return user

def update_user_profile(*, user: User, first_name: Optional[str] = None, last_name: Optional[str] = None, phone_number: Optional[str] = None, email: Optional[str] = None, image=None) -> User:
    if first_name is not None:
        user.first_name = first_name
    if last_name is not None:
        user.last_name = last_name
    if phone_number is not None:
        user.phone_number = phone_number
    if email is not None:
        user.email = email
    if image is not None:
        user.image = image
        
    user.save()
    return user
