from rest_framework.permissions import AllowAny , IsAuthenticated
from rest_framework.views import APIView
class SouqAPIMixin :
    success_message = {}
class PublicAPIMixin(SouqAPIMixin):
    permission_classes = [AllowAny]
class CustomerAPIMixin(SouqAPIMixin):
    permission_classes = [IsAuthenticated]
class PublicAPIView(PublicAPIMixin, APIView):
    pass
class CustomerAPIView(CustomerAPIMixin, APIView):
    pass
