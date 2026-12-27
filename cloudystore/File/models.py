from django.db import models
from user.models import User
# Create your models here.


class File(models.Model):
    file_id = models.AutoField(primary_key=True)
    file_name = models.CharField(max_length=300)
    type = models.CharField(max_length=50)
    #user_id = models.IntegerField()
    user=models.ForeignKey(User,on_delete=models.CASCADE)

    status = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'file'
