from  django.contrib.auth import get_user_model , password_validation
from  django.core.exceptions import ValidationError

def _validate_password(password:str  ,user , field):
    try :
        password_validation.validate_password(password , user)
    except ValidationError as error:
        raise ValidationError({field:list(error.messages)})from error
def user_register(email:str ,  password:str , first_name:str , last_name:str):
    User = get_user_model()
    user  = User(
        email=email.strip() , first_name = first_name.strip() , last_name = last_name.strip()
    )
    errors = {}
    try :
        user.full_clean(exclude=['password'])
    except ValidationError as e :
        errors.update(e.message_dict)
    try :
        _validate_password(password , user , 'password')
    except ValidationError as e :
        errors.update(e.message_dict)
    if errors :
        raise ValidationError(errors)
    user.set_password(password)
    user.save()
    return user