from rest_framework import serializers
from .models import User
import pgpy
from pgpy.constants import PubKeyAlgorithm, KeyFlags, HashAlgorithm, SymmetricKeyAlgorithm, CompressionAlgorithm

class RegisterSerializer(serializers.ModelSerializer):
    # 비밀번호: 쓰기 전용 (응답에 포함되지 않음)
    password = serializers.CharField(write_only=True)
    
    # 개인키: 읽기 전용 (회원가입 응답에만 포함됨)
    generated_private_key = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'password', 'phone_number', 
            'organization', 'department', 'pgp_key', 'generated_private_key'
        ]
        extra_kwargs = {
            'pgp_key': {'read_only': True},  # 서버 자동 생성
        }

    def create(self, validated_data):
        # 1. PGP 키 쌍 생성 (RSA 4096)
        # (보안 강도를 위해 4096비트 사용)
        key = pgpy.PGPKey.new(PubKeyAlgorithm.RSAEncryptOrSign, 4096)
        uid = pgpy.PGPUID.new(validated_data['username'], email=validated_data['email'])
        
        key.add_uid(uid, usage={KeyFlags.Sign, KeyFlags.EncryptCommunications, KeyFlags.EncryptStorage},
                    hashes=[HashAlgorithm.SHA256],
                    ciphers=[SymmetricKeyAlgorithm.AES256],
                    compression=[CompressionAlgorithm.ZLIB])

        # 2. 키 추출 (문자열 변환)
        public_key_str = str(key.pubkey)
        private_key_str = str(key)

        # 3. 데이터 준비
        # validated_data에 공개키 추가
        validated_data['pgp_key'] = public_key_str
        
        # ★ [중요 개선] 비밀번호를 validated_data에서 분리(pop)합니다.
        # create_user 함수에 password 인자로 명확히 넘겨주어야 안전하게 해싱됩니다.
        password = validated_data.pop('password')

        # 4. 사용자 생성 (create_user 사용 -> 비밀번호 암호화 수행)
        # 나머지 데이터(**validated_data)에는 email, phone_number 등이 들어있습니다.
        user = User.objects.create_user(password=password, **validated_data)

        # 5. 개인키 임시 저장 (응답용)
        # 시리얼라이저 Context에 저장해두면 to_representation에서 꺼낼 수 있습니다.
        self.context['generated_private_key'] = private_key_str
        
        return user

    def to_representation(self, instance):
        # 응답 데이터 생성 시 호출됨
        data = super().to_representation(instance)
        
        # create()에서 저장해둔 개인키가 있다면 응답에 포함시킴
        if 'generated_private_key' in self.context:
            data['generated_private_key'] = self.context['generated_private_key']
            
        return data
    
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)

class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        # 사용자가 수정 가능한 필드만 나열
        fields = ['phone_number', 'department', 'pgp_key', 'organization']
        
        # 혹시라도 해킹 시도로 다른 필드를 보내도 무시하거나 에러 냄
        extra_kwargs = {
            'phone_number': {'required': False},
            'department': {'required': False},
            'pgp_key': {'required': False},
            'organization': {'required': False},
        }

#관리자 승인
class UserApproveSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['is_approved']