from django.db import models

class ThreatLog(models.Model):
    # 위협 내용 (예: "랜섬웨어 탐지됨")
    message = models.CharField(max_length=200)
    # 발생 시간 (자동 저장)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message
