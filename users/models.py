from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    # [비밀번호 필드]는 AbstractUser에 내장되어 있어 선언 불필요 (자동 암호화)

    # 1. 필수 식별 정보
    email = models.EmailField(
        unique=True,
        null=False, blank=False,
        verbose_name="이메일",
        help_text="로그인 ID로 사용됩니다."
    )
    phone_number = models.CharField(
        max_length=20,
        unique=True,
        null=False, blank=False,
        verbose_name="연락처",
        help_text="긴급 알림용 (- 없이 입력)"
    )

    # 2. 소속 정보
    organization = models.CharField(
        max_length=100, 
        null=False, blank=False,
        verbose_name="소속 기관/회사"
    )
    department = models.CharField(
        max_length=50, 
        null=False, blank=False,
        verbose_name="부서"
    )

    # 3. PGP 키
    pgp_key = models.TextField(
        null=False, blank=True,
        verbose_name="PGP 공개키"
    )
    
    # 4. 상태 정보
    is_approved = models.BooleanField(default=False, verbose_name="관리자 승인 여부")

    # ★ 설정: 이메일을 로그인 ID로 사용
    USERNAME_FIELD = 'email'
    # 슈퍼유저 생성 시 추가로 입력받을 필드들 (username은 AbstractUser 필수라 포함)
    REQUIRED_FIELDS = ['username', 'phone_number', 'organization', 'department']

    def __str__(self):
        return f"[{self.id}] {self.username} ({self.organization})"