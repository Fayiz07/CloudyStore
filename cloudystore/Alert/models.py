from django.db import models

# Create your models here.



class Alert(models.Model):
    alert_id = models.AutoField(primary_key=True)
    alert = models.CharField(db_column='Alert', max_length=50)  # Field name made lowercase.
    date = models.DateField()
    time = models.TimeField()

    class Meta:
        managed = False
        db_table = 'alert'

