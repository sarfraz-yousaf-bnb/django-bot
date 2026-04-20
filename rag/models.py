from django.db import models
from accounts.models import User

# Create your models here.
class UploadedFile(models.Model):
    
    file = models.FileField(upload_to='uploaded_files/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_files')

    def __str__(self):
        return self.file.name
