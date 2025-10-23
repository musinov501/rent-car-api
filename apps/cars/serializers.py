from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Car, Rental



class CarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = ['id', 'brand', 'model', 'year', 'price_per_day']
        
    
class CarRentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rental
        fields = ['start_date', 'days', 'payment_method']
        

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        
    
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user
    
    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("email already in use")
        return value
    
    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already in use")
        return value
    
    
class ProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    rentals_count = serializers.SerializerMethodField()
    
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'full_name', 'rentals_count']
        
        
    def get_full_name(self, obj):
        if obj.first_name or obj.last_name:
            return f"{obj.first_name} {obj.last_name}".strip()
        return obj.username
    
    
    def get_rentals_count(self, obj):
        return Rental.objects.filter(user=obj).count()
    
    
class RentalListSerializer(serializers.ModelSerializer):
    car = CarSerializer(read_only=True)
    
    class Meta:
        model = Rental
        fields = ['id', 'car','days',  'total_price', 'payment_method', 'start_date', 'created_at']
        


