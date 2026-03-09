from django.db import models

# Create your models here.

from django.db import models
from django.contrib.auth.models import User

class Note(models.Model):
    owner= models.ForeignKey(User, on_delete=models.CASCADE)
    content= models.TextField()
    is_private= models.BooleanField(default=True)

    def __str__(self):
        return f"Note {self.id} by {self.owner.username}"