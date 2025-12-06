from rest_framework import generics, views, status, permissions
from django.contrib.auth import authenticate, login, logout
from rest_framework.response import Response
from .models import User
from .serializers import RegisterSerializer, LoginSerializer, UserUpdateSerializer, UserApproveSerializer
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated

# 인증 관련 임포트 추가
from rest_framework.authentication import SessionAuthentication
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

# ★ [핵심 해결책] CSRF 검사를 강제로 건너뛰는 커스텀 세션 인증 클래스
class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return  # 아무것도 하지 않음 (CSRF 검사 통과)

# 1. 회원가입 뷰
@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    authentication_classes = []

# 2. 로그인 뷰
@method_decorator(csrf_exempt, name='dispatch')
class LoginView(views.APIView):
    authentication_classes = [] 
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']

            user = authenticate(request, username=email, password=password)

            if user is not None:
                login(request, user)
                return Response({
                    "message": "로그인 성공",
                    "user_id": user.id,
                    "email": user.email,
                    "organization": user.organization
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    "error": "이메일 또는 비밀번호가 올바르지 않습니다."
                }, status=status.HTTP_401_UNAUTHORIZED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 3. 회원 정보 수정 뷰
class UserProfileView(generics.RetrieveUpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    # ★ [핵심] 여기서 커스텀 인증 클래스를 사용합니다.
    # (세션은 인식하지만, CSRF는 검사하지 않게 됨)
    authentication_classes = [CsrfExemptSessionAuthentication]

    def get_object(self):
        return self.request.user
    
#회원 정보 조회/수정/탈퇴 뷰
class UserProfileView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    # (아까 추가한 CSRF 면제용 커스텀 인증 클래스 유지)
    authentication_classes = [CsrfExemptSessionAuthentication]

    def get_object(self):
        return self.request.user

    # ★ 변경점 2: 실제 삭제(Hard Delete) 대신 '비활성화(Soft Delete)' 로직으로 덮어쓰기
    def perform_destroy(self, instance):
        instance.is_active = False  # 계정을 비활성화 상태로 변경
        instance.save()             # DB에 저장

# 4. 관리자 전용 승인 뷰 (UpdateAPIView 사용)
class UserApproveView(generics.UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserApproveSerializer
    
    # ★ 핵심: 관리자(is_staff=True)만 접근 가능
    permission_classes = [IsAdminUser]
    
    # 세션 인증 시 CSRF 에러 방지 (아까 만든 커스텀 클래스 재사용)
    authentication_classes = [CsrfExemptSessionAuthentication]

# 5. 로그아웃 뷰
@method_decorator(csrf_exempt, name='dispatch')
class LogoutView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    # ★ 핵심: CSRF 검사를 건너뛰고 세션만 처리
    authentication_classes = [CsrfExemptSessionAuthentication]

    def post(self, request):
        logout(request) # 서버 세션 삭제 & 쿠키 삭제
        return Response({"message": "성공적으로 로그아웃되었습니다."}, status=status.HTTP_200_OK)