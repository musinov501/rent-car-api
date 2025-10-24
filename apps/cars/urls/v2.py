from django.urls import path
from apps.cars.views.car_list import (CarListAPIView2, 
                    CarRentCreateAPIView, 
                    LogoutAPIView, 
                    RegisterAPIView, 
                    ProfileRetrieveAPIView, 
                    CarRetrieveAPIView, RentalCancelAPIView,
                    RentalListAPIView)
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
app_name = 'cars'


urlpatterns = [
    path('register/', RegisterAPIView.as_view(), name='register'),
    path('', CarListAPIView2.as_view(), name='car-list'),
    path('cars/<int:pk>/', CarRetrieveAPIView.as_view(), name='car-detail'),
    path('cars/<int:pk>/rent/', CarRentCreateAPIView.as_view(), name='car-rent'),
    path('profile/', ProfileRetrieveAPIView.as_view(), name='profile'),
    path('rentals/', RentalListAPIView.as_view(), name='rental-list'),
    path('rentals/<int:pk>/cancel/', RentalCancelAPIView.as_view(), name='rental-cancel'),
    
    
    
    
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    
]
