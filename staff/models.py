
from django.db import models

from business.models import *

from platformowners.models import *

from platformowners.mixin import FileCleanupMixin



class tblstaff(FileCleanupMixin, models.Model):
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	surname=models.CharField(max_length=20)
	firstname=models.CharField(max_length=20)
	othername=models.CharField(max_length=20)
	email=models.EmailField(max_length=200)
	phone=models.CharField(max_length=11)
	photo=models.ImageField(upload_to='staff-pix/', null=True,blank=True)
	staff_code=models.CharField(max_length=41)
	status= models.BooleanField()
	
	def __unicode__(self):
		return '%s %s %s'%(self.surname,self.firstname,self.othername)
		

tblstaff.setup_file_cleanup()




class tblsectionmanager(models.Model):
	platformowner=models.ForeignKey(tblplatformowners,on_delete=models.CASCADE)
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	staff=models.ForeignKey(tblstaff,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	manager_code=models.CharField(max_length=40)
	status = models.BooleanField()

	def __unicode__(self):
		return '%s %s %s'%(self.staff,self.section,self.status)








class tblteacher(models.Model):
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	staff=models.ForeignKey(tblstaff,on_delete=models.CASCADE)
	admin = models.BooleanField()
	principal = models.BooleanField()
	teacher = models.BooleanField()
	status = models.BooleanField()

	def __unicode__(self):
		return '%s %s %s'%(self.staff,self.principal,self.status)