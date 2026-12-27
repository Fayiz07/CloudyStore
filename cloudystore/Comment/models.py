from django.db import models
from user.models import User
# Create your models here.


class Comment(models.Model):
    comment_id = models.AutoField(primary_key=True)
    comment = models.CharField(max_length=50)
    date = models.DateField()
    time = models.TimeField()
    # user_id = models.IntegerField()
    user=models.ForeignKey(User,on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'comment'
