from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    class Roles(models.TextChoices):
        SUPERADMIN = 'superadministrador', 'Superadministrador'
        ADMIN      = 'administrador', 'Administrador'
        DOCENTE    = 'docente', 'Docente'
        ESTUDIANTE = 'estudiante', 'Estudiante'

    role = models.CharField(
        max_length=20,
        choices=Roles.choices,
        default=Roles.ESTUDIANTE
    )

    def is_superadmin(self):
        return self.role == self.Roles.SUPERADMIN

    def is_admin(self):
        return self.role in {self.Roles.SUPERADMIN, self.Roles.ADMIN}

    def is_docente(self):
        return self.role == self.Roles.DOCENTE

    def is_estudiante(self):
        return self.role == self.Roles.ESTUDIANTE
