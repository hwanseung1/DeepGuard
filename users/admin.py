from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

# 커스텀 유저 모델을 관리자 페이지에서 보기 좋게 설정
class CustomUserAdmin(UserAdmin):
    model = User
    
    # 1. 목록 화면에서 보여줄 컬럼들
    list_display = ['email', 'username', 'organization', 'department', 'is_approved', 'is_staff']
    
    # 2. 상세 수정 화면에서 보여줄 필드 구성 (기존 UserAdmin + 커스텀 필드)
    fieldsets = UserAdmin.fieldsets + (
        ('추가 정보', {'fields': ('phone_number', 'organization', 'department', 'pgp_key', 'is_approved')}),
    )
    
    # 3. 유저 생성 화면에서 보여줄 필드 구성
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('email', 'phone_number', 'organization', 'department', 'pgp_key', 'is_approved')}),
    )
    
    # 4. 정렬 기준 (이메일 순)
    ordering = ['email']

class CustomUserAdmin(UserAdmin):
    # ... 기존 설정 ...
    list_filter = ('is_approved', 'organization', 'department') # 필터 추가
    list_display = ['email', 'username', 'organization', 'is_approved'] # 목록에 승인여부 표시

# 모델 등록
admin.site.register(User, CustomUserAdmin)