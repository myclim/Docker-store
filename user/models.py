from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        unique=True,
        verbose_name="Телефон"
    )
    image = models.ImageField(
        upload_to='users/',
        blank=True,
        null=True,
        verbose_name="Аватар"
    )

    class Meta:
        db_table = 'user'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        
    def __str__(self):
        return self.username
    