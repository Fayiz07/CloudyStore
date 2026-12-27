from django.db import models
from user.models import User
# Create your models here.


class Friends(models.Model):
    friend_id = models.AutoField(primary_key=True)
    friend_name = models.CharField(db_column='friend name', max_length=50)  # Field renamed to remove unsuitable characters.
    age = models.IntegerField()
    gender = models.CharField(max_length=50)
    email = models.CharField(max_length=50)
    address = models.CharField(max_length=50)
    status = models.CharField(max_length=50)
    # user_id = models.IntegerField()
    user=models.ForeignKey(User, on_delete=models.CASCADE)


    class Meta:
        managed = False
        db_table = 'friends'
