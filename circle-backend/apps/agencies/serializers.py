from rest_framework import serializers
from .models import TravelAgency


class TravelAgencySerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()
    
    def get_logo_url(self, obj):
        if obj.logo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.logo.url)
            return f"http://localhost:8000{obj.logo.url}"
        return None
    
    class Meta:
        model = TravelAgency
        fields = [
            'id',
            'name',
            'description',
            'is_active',
            'contact_person',
            'phone_number',
            'email',
            'address',
            'logo',
            'logo_url',
            'commission_percent',
            'payme_merchant_id',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']