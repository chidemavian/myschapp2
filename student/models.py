from django.db import models


from business.models import *

from platformowners.mixin import FileCleanupMixin


class tblparents(FileCleanupMixin, models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    surname = models.CharField("Name", max_length=275)
    firstname = models.CharField("Name", max_length=275)
    othername = models.CharField("Name", max_length=275)
    address = models.CharField('Address', max_length=200)
    fathernumber = models.CharField('Phone Number', max_length=35, null=True,blank=True )
    mothernumber = models.CharField('Phone Number', max_length=35, null=True )
    e_mail = models.EmailField('Father E-mail', max_length=200)
    picture = models.ImageField('Passport', upload_to='parentpix/', null=True,blank=True)
    parentcode = models.CharField("Name", max_length=275)
    parent_status = models.BooleanField(default=True)
    

    def __unicode__(self):
        return u'%s  %s %s' %(self.surname,self.e-mail,self.motherphone)


tblparents.setup_file_cleanup()



class tblstudents(FileCleanupMixin,models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    parent=models.ForeignKey(tblparents,on_delete=models.CASCADE)
    firstname = models.CharField(max_length=75)
    surname = models.CharField(max_length=75)
    othername = models.CharField(max_length=75)
    address = models.CharField(max_length=200)
    gender = models.CharField(max_length=15)
    admitted_session =models.CharField(max_length=200)
    
    birth_date = models.DateField()
    admissionno = models.CharField(max_length=75)
    studentpicture = models.ImageField(upload_to='studentpix/', null=True,blank=True)
    gone = models.BooleanField()
    house = models.CharField(max_length=25)


    def __unicode__(self):
        return '%s %s %s' %(self.firstname,self.surname,self.othername)

tblstudents.setup_file_cleanup()
    



class tblwithdrawnstudent(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    student=models.ForeignKey(tblstudents,on_delete=models.CASCADE)

    reason = models.TextField('Reason for Withdrawal')
    date_withdrawn = models.DateField('Date of Withdrawal')
    admitted_session = models.CharField('Withdrwal Session',max_length=15)
    term = models.CharField(max_length=15)
    # userid = models.CharField("User Id",max_length= 250)

    def __unicode__(self):
        return '%s %s %s' %(self.student,self.date_withdrawn,self.reason)


