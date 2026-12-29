from django.db import models
from django.core.validators import FileExtensionValidator
# Create your models here.


class Photo(models.Model):
    id = models.AutoField(primary_key=True)
    image = models.ImageField(upload_to='photos/',validators=[FileExtensionValidator(['jpg','jpeg','png'])],help_text='Upload images in jpg or png format')

    def __str__(self):
         return self.image.url

class Poster(models.Model):
    id = models.AutoField(primary_key=True)
    image = models.ImageField(upload_to='photos/',validators=[FileExtensionValidator(['jpg','jpeg','png'])],help_text='Upload images in jpg or png format')

    def __str__(self):
         return self.image.url

class Event(models.Model):
     id = models.AutoField(primary_key=True)
     name = models.TextField(null=False)
     image = models.ImageField(upload_to='photos/',validators=[FileExtensionValidator(['jpg','jpeg','png'])],help_text='Upload images in jpg or png format',null=True)
     short_des = models.TextField(null=True)
     long_desc = models.TextField(null=True)
     is_registration_open = models.BooleanField(default=False,null=False,help_text='Check if the event require a registration')
     reg_link = models.URLField(blank=True,null=True)

     def __str__(self):
         return self.name

class Blog(models.Model):
     id = models.AutoField(primary_key=True)
     heading = models.TextField(null=False)
     content = models.TextField(null=False)
     author_name = models.TextField(null=False)
     author_desig = models.TextField(null=False)
     image = models.ImageField(upload_to='blog/',validators=[FileExtensionValidator(['jpg','jpeg','png'])],help_text='Upload images in jpg or png format',null=True,blank=True)

     def __str__(self):
         return self.heading

class GeneralBody(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name =  models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False,default="#")
    picture = models.ImageField(upload_to='blog/',validators=[FileExtensionValidator(['jpg','jpeg','png'])],help_text='Upload images in jpg or png format',null=True)

    def __str__(self):
         return self.position

class ComSoc(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name =  models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False,default="#")
    picture = models.ImageField(upload_to='blog/',validators=[FileExtensionValidator(['jpg','jpeg','png'])],help_text='Upload images in jpg or png format',null=True)

    def __str__(self):
         return self.position
    
class WIE(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name =  models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False,default="#")
    picture = models.ImageField(upload_to='blog/',validators=[FileExtensionValidator(['jpg','jpeg','png'])],help_text='Upload images in jpg or png format',null=True)

    def __str__(self):
         return self.position

class CS(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name =  models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False,default="#")
    picture = models.ImageField(upload_to='blog/',validators=[FileExtensionValidator(['jpg','jpeg','png'])],help_text='Upload images in jpg or png format',null=True)

    def __str__(self):
         return self.position

class SPS(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name =  models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False,default="#")
    picture = models.ImageField(upload_to='blog/',validators=[FileExtensionValidator(['jpg','jpeg','png'])],help_text='Upload images in jpg or png format',null=True)

    def __str__(self):
         return self.position


class SIGHT(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name = models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False, default="#")
    picture = models.ImageField(upload_to='blog/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])], help_text='Upload images in jpg or png format', null=True)

    def __str__(self):
        return f"{self.name} - {self.position}"


class TechTeam(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name = models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False, default="#")
    picture = models.ImageField(upload_to='blog/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])], help_text='Upload images in jpg or png format', null=True)

    def __str__(self):
        return f"{self.name} - {self.position}"


class ContentTeam(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name = models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False, default="#")
    picture = models.ImageField(upload_to='blog/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])], help_text='Upload images in jpg or png format', null=True)

    def __str__(self):
        return f"{self.name} - {self.position}"


class PublicityTeam(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name = models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False, default="#")
    picture = models.ImageField(upload_to='blog/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])], help_text='Upload images in jpg or png format', null=True)

    def __str__(self):
        return f"{self.name} - {self.position}"


class DesignTeam(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(null=True)
    name = models.TextField(null=False)
    position = models.TextField(null=False)
    linkedin_link = models.TextField(null=False, default="#")
    picture = models.ImageField(upload_to='blog/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])], help_text='Upload images in jpg or png format', null=True)

    def __str__(self):
        return f"{self.name} - {self.position}"