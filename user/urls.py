from django.urls import path
from user.views import UserLoginView, UserProfileView, UserRegisterView, UserUpdateView, user_logout


app_name = 'user'

urlpatterns = [
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('register/', UserRegisterView.as_view(), name='register'),
    path('logout/', user_logout, name='logout'),
    path('update/', UserUpdateView.as_view(), name='update')
]