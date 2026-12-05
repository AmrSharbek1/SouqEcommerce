from django.utils.translation import gettext as _
from rest_framework import serializers, status
from rest_framework.response import Response
from apps.accounts.services import user_register
from apps.core.apis import PublicAPIView
class UserRegisterAPIView(PublicAPIView):
    """
    API view for user registration.
    """
    success_message = {'POST':_('User registered successfully.')}
    class InputSerializer(serializers.Serializer):
        
        email  =serializers.EmailField(required = True)
        password= serializers.CharField(required = True , write_only = True)
        frist_name = serializers.CharField(required = True)
        last_name = serializers.CharField(required = True)
    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField()
        email = serializers.EmailField()
        first_name = serializers.CharField()
        last_name = serializers.CharField()
        is_staff = serializers.BooleanField()
        roles = serializers.SerializerMethodField()
        data_joined = serializers.DateTimeField()
        def get_roles(self, user):
            roles = []
            for group in user.group.all():
                roles.append(group.name)
            return roles
    def post(self , request):
        input_serializer = self.InputSerializer(data = request.data)
        input_serializer.is_valid(raise_exception=True)
        user  = user_register(**input_serializer.validated_data)
        return Response(
            self.OutputSerializer(user).data , status=status.HTTP_201_CREATED
        )