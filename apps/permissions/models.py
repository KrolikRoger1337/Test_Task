from django.db import models
from apps.users.models import User

class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class UserRole(models.Model):
    # Исправляем ForeignKey на User - можно импортировать напрямую
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_roles')
    
    class Meta:
        unique_together = ('user', 'role')
    
    def __str__(self):
        return f"{self.user.email} - {self.role.name}"

class BusinessElement(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class AccessRolesRule(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='rules')
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE, related_name='rules')
    
    read_own = models.BooleanField(default=False)
    read_all = models.BooleanField(default=False)
    create_own = models.BooleanField(default=False)
    update_own = models.BooleanField(default=False)
    update_all = models.BooleanField(default=False)
    delete_own = models.BooleanField(default=False)
    delete_all = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ('role', 'element')
    
    def __str__(self):
        return f"{self.role.name} - {self.element.name}"