from django.db import models
##from django.contrib.admin.models import User
# from PIL import Image
from staff.models import *
from business.models import *
from setup.models import *

# Create your models here.


class tbluserprofile(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    staffrec=models.ForeignKey(tblstaff,on_delete=models.CASCADE)

    platformownwer = models.BooleanField()
    platformadmin = models.BooleanField()
    status = models.BooleanField()
    email = models.EmailField(max_length=150)
    password = models.CharField(max_length=150)
    
    

    def __unicode__(self):
        return "%s , ---: %s ,---%s,--%s" %(self.email,self.password,self.status,self.staffrec)




class tblcurrentsession(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    session = models.CharField('Current Session',max_length= 25)

    def __unicode__(self):
        return "%s %s" %(self.session,self.branch)




class tbladmissionsofficer(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    staff=models.ForeignKey(tblstaff,on_delete=models.CASCADE)
    admission_officer_code=models.CharField(max_length=40)
    status = models.BooleanField()

    def __unicode__(self):
        return '%s %s %s'%(self.staff,self.admission_officer_code,self.status)

class tblclassteacher(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    staffrec=models.ForeignKey(tblstaff,on_delete=models.CASCADE)
    room = models.ForeignKey(tblbusinessstreamrooms,on_delete=models.CASCADE)
    status = models.BooleanField()
    session = models.CharField('Session', max_length=25)

    def __unicode__(self):
        return "%s %s %s" %(self.branch,self.staffrec,self.room)
    





class tblsubjectteacher(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    staffrec=models.ForeignKey(tblstaff,on_delete=models.CASCADE)
    stream=models.ForeignKey(tblbusinessstream,on_delete=models.CASCADE)
    room = models.ForeignKey(tblbusinessstreamrooms,on_delete=models.CASCADE)
    session = models.CharField('Session', max_length=25)
    term = models.CharField('Term', max_length=25)
    subject = models.CharField( max_length=35)
    status = models.BooleanField()

    def __unicode__(self):
        return "%s %s" %(self.room,self.subject)



class tblterm(models.Model):
    branch =models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    session = models.CharField(max_length=25)
    term =models.CharField(max_length=9)
    status = models.BooleanField(max_length= 15)
    start_date = models.DateField(null=True,blank=True)
    duration = models.CharField(max_length=5,default=100)

    def __unicode__(self):
        return " Term :-%s , Status -: %s " %(self.term,self.status)



class tblde(models.Model):
    branch =models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
    status = models.BooleanField()

    def __unicode__(self):
        return '%s'%(self.status)


class tblreportsheet(models.Model):
    branch =models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    reportsheet= models.CharField(max_length=25)
    status= models.BooleanField()

    def __unicode__(self):
        return '%s %s'  %(self.reportsheet,self.status)






class tblrunp(models.Model):
    branch =models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    session = models.CharField(max_length=25)
    klass = models.CharField(max_length=25)
    term = models.CharField(max_length=25)
    arm = models.CharField(max_length=25)
    reportsheet = models.CharField(max_length=25)
    subject = models.CharField(max_length=25)
    time = models.TimeField(max_length=25)
    status = models.BooleanField(default=False)
    tblrunp_code= models.CharField(max_length=25)

    def __unicode__(self):
        return '%s %s'%(self.klass, self.status)




class tblresult(models.Model):
    branch =models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    term = models.CharField('Term', max_length=25)
    session = models.CharField('Session',max_length=100)
    reportsheet = models.CharField('Reportsheet',max_length=100)
    deadline = models.DateField(blank=True)

    def __unicode__(self):
        return " Term :-%s , deadline: -%s " %(self.term,self.deadline)





class tblcom(models.Model):
    branch =models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)
    startt = models.IntegerField()
    stopp = models.IntegerField()
    comment = models.CharField('Comment',max_length= 5000)

    def __unicode__(self):
        return  u'%s %s %s %s' % (self.stopp,self.id,self.startt,self.comment)


class tblcomdone(models.Model):
    branch =models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    term = models.CharField(max_length=20)
    session = models.CharField(max_length=20)
    reportsheet = models.CharField(max_length=20)
    # ddate = models.DateField(default='2025/3/4')
    # ttime= models.TimeField(default='20:25:9')

    def __unicode__(self):
        return  u'%s %s %s' % (self.term,self.id,self.reortsheet)


# class groupteacher(models.Model):
#     teachername = models.CharField('Username', max_length=125)
#     subject = models.CharField('Subject', max_length=125)
#     klass = models.CharField('Class', max_length=25)
#     group = models.CharField('Group', max_length=35)
#     session = models.CharField('Session', max_length=25)
#     creator = models.CharField('User Id',max_length=100)
#     status = models.CharField('Teacher Status',max_length= 15)
#     def __unicode__(self):
#         return " Teacher's Name :-%s , Subject -: %s ,Class :-%s,Arm :-%s, Session :- %s" %(self.teachername,self.subject,self.klass,self.group,self.session)

#     class Meta:
#         ordering = ['id']
#         verbose_name_plural = 'Group Teacher Profile'



# class tblrpin(models.Model):
#     rpin = models.CharField('Pin', max_length=125)
#     rserial = models.CharField('Serial Number', max_length=125)
#     status = models.CharField('Status', max_length=125)
#     def __unicode__(self):
#         return "rpin: %s, rserial:%s, status:%s" %(self.rpin, self.rserial,self.status)

#         class meta:
#             ordering =['id']
#             verbose_name_plural = 'Valid Pin Profile'


# class tblexpress(models.Model):
#     count = models.CharField('count', max_length=125)
#     admno = models.CharField('Admission not', max_length=125)
#     klass = models.CharField('Class', max_length=125)
#     term = models.CharField('Term', max_length=125)
#     session = models.CharField('Session', max_length=125)
#     pin = models.CharField('pin', max_length=125)

#     def __unicode__(self):
#         return 'count:%s, admno:%s , klass:%s, term:%s,session:%s, pin:%s' %(self.count, self.admno, self.klass,self.term, self.session,self.pin)

#         class meta:
#             ordering =['id']
#             verbose_name_plural = 'Used Pin Profile'

        
        




# class Principal(models.Model):
#     teachername = models.CharField('Username', max_length=125)
#     session = models.CharField('Session', max_length=25)
#     userid = models.CharField('User Id', max_length=125)


#     def __unicode__(self):
#         return " Teacher's Name :-%s  ,Session :-%s,Userid :- %s" %(self.teachername,self.session,self.userid)

#     class Meta:
#         ordering = ['id']
#         verbose_name_plural = 'Principal Profile'

# class tblpin(models.Model):
#     ydate = models.DateField('Date')
#     pin = models.CharField("PIN",max_length = 290,null = False )
#     used = models.CharField("Used",max_length = 290,null = False )
#     def __unicode__(self):
#         return  u'%s - %s - %s' % (self.ydate,self.pin,self.used)
#     class Meta:
#         ordering =['ydate',]
#         verbose_name_plural = "Yearly PIN"



# class tblcf(models.Model):
#     term = models.CharField('Term', max_length=25)
#     session = models.CharField('Session',max_length=100)
#     deadline = models.DateField(blank=True)
#     def __unicode__(self):
#         return " Term :-%s , deadline -: %s " %(self.term,self.deadline)
#     class Meta:
#         ordering = ['term']
#         verbose_name_plural = 'Course Form Table'



















# class tblexceptions(models.Model):
#     user = models.CharField('Term', max_length=25)
#     duration = models.IntegerField('Session',max_length=100)
#     start_date = models.DateField(blank=True)
#     status = models.BooleanField('Staff Affairs', default=False)

#     def __unicode__(self):
#         return '%s %s %s'%(self.user,self.duration,self.status)






