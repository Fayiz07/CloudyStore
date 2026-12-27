from django.db import models
from Friends.models import Friends
from user.models import User
# Create your models here.


class Request(models.Model):
    req_id = models.AutoField(primary_key=True)
    status = models.CharField(max_length=50)
    date = models.DateField()
    time = models.TimeField()
    # user_id = models.IntegerField()
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    sender_id = models.IntegerField()
    # sender=models.ForeignKey(User, on_delete=models.CASCADE)
    receiver_id = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'request'
