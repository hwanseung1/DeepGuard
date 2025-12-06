from django.shortcuts import render
from .models import ThreatLog  # 1. 모델 가져오기

def index(request):
    # 2. DB에서 모든 로그 가져오기 (최신순 정렬)
    latest_logs = ThreatLog.objects.order_by('-created_at')
    
    # 3. 템플릿에 전달할 데이터 포장
    context = {
        'logs': latest_logs
    }
    
    # 4. HTML 파일(common/index.html)에 데이터를 담아서 렌더링
    return render(request, 'common/index.html', context)
