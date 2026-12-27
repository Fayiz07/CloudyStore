from django.db import models

# Create your models here.


class RecycleBin(models.Model):
    bin_id = models.AutoField(primary_key=True)
    bin_name = models.CharField(db_column='bin name', max_length=500)  # Field renamed to remove unsuitable characters.
    date = models.DateField()
    time = models.TimeField()
    user_id = models.IntegerField(default=0)
    file_type = models.CharField(max_length=50, default='Personal')

    class Meta:
        managed = False
        db_table = 'recycle_bin'
