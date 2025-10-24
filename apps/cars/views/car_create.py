from django.shortcuts import render
from rest_framework import generics, mixins
from django.contrib.auth.models import User
from apps.cars.models import Car, Rental
from apps.cars.serializers import CarSerializer, CarRentCreateSerializer, RegisterSerializer, ProfileSerializer, RentalListSerializer
from apps.cars.pagination import CustomPageNUmberPagination
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework.permissions import AllowAny
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

# Create your views here.

class CarListAPIView(generics.ListCreateAPIView):
    permission_classes = [AllowAny]
    queryset = Car.objects.all()
    serializer_class = CarSerializer
    pagination_class = CustomPageNUmberPagination
    
    
    def get_queryset(self):
        cars = Car.objects.all()
        
        brand = self.request.query_params.get('brand')
        ordering = self.request.query_params.get('ordering')
        is_available = self.request.query_params.get('is_available')
        
        
        if brand:
            cars = cars.filter(brand__icontains=brand)
        if ordering:
            if ordering and ordering in ['price_per_day', '-price_per_day']:
                cars = cars.order_by(ordering)
        if is_available and ordering in ['True', 'False']:
            cars = cars.filter(is_available=bool(is_available))
            
        return cars
    

class CarRentCreateAPIView(GenericAPIView):
    serializer_class = CarRentCreateSerializer
    permission_classes = [IsAuthenticated]
    queryset = Car.objects.all()
    
    def post(self, request, pk):
        car = self.get_object()
        serializer = CarRentCreateSerializer(data=request.data)
        
        if serializer.is_valid():
            days = serializer.validated_data['days']
            payment_method = serializer.validated_data['payment_method']
            total_price = car.price_per_day * days
            
            rental = Rental.objects.create(
                user=request.user,
                car=car,
                days=days,
                total_price=total_price,
                payment_method=payment_method
            )
            car.is_available = False
            car.save()
            
            return Response({'message': 'Car rented successfully!'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    

class RegisterAPIView(mixins.CreateModelMixin, GenericAPIView):
    serializer_class = RegisterSerializer
    queryset = User.objects.all()
    
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "message": "User registered successfully"
        }, status=status.HTTP_201_CREATED)
    
class LogoutAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
     
     
    def post(self, request, *args, **kwargs):
        try:
            refresh_token = request.data['refresh']
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {'detail': 'Successfully logged out'}, status=status.HTTP_205_RESET_CONTENT
            )
        except KeyError:
            return Response(
                {'error': 'Refresh token is required'}, status=status.HTTP_400_BAD_REQUEST
            )
            
        except TokenError:
            return Response(
                {'error': 'Invalid or expired token'}, status=status.HTTP_400_BAD_REQUEST
            )
            
class ProfileRetrieveAPIView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer
    
    def get_object(self):
        return self.request.user
    

class CarRetrieveAPIView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    queryset = Car.objects.all()
    serializer_class = CarSerializer        
            
            
class RentalListAPIView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RentalListSerializer
    pagination_class = CustomPageNUmberPagination 

    def get_queryset(self):
        user = self.request.user
        rentals = user.rentals.all().order_by('-created_at')  
        

        
        status_param = self.request.query_params.get('status')
        ordering_param = self.request.query_params.get('ordering')

        if status_param:
            rentals = rentals.filter(status=status_param)

        if ordering_param:
            rentals = rentals.order_by(ordering_param)

        return rentals
    

class RentalCancelAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RentalListSerializer
    
    def post(self, request, pk):
        user = request.user
        try:
            rental = Rental.objects.get(pk=pk, user=user)
        except Rental.DoesNotExist:
            return Response({'error': 'Rental not found'}, status=status.HTTP_404_NOT_FOUND)
        
        if rental.is_returned != 'active':
            return Response({'error': 'Only active rentals can be canceled'}, status=status.HTTP_400_BAD_REQUEST)
        
        rental.is_returned = 'canceled'
        rental.car.is_available = True
        rental.car.save()
        rental.save()
        
        return Response({'message': 'Rental canceled successfully'}, status=status.HTTP_200_OK)