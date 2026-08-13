from django.db import models


# from PIL import Image

from business.models import *

from platformowners.models import *











    
class tblbusinessstreamrooms(models.Model): #structures
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
    subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)
    stream=models.ForeignKey(tblbusinessstream,on_delete=models.CASCADE)
    room = models.CharField(max_length=20)
    status= models.BooleanField()
    department=models.ForeignKey(tblbusinesssubjectdept,on_delete=models.CASCADE)
    streamrooms_code = models.CharField(max_length=30)  
    def __unicode__(self):
        return '%s %s %s'%(self.section,self.room,self.status)






class tblbusinesssubject(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
    subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)
    subject = models.CharField(max_length=75)
    subject_code=models.CharField(max_length=40)
    category=models.CharField(max_length=40) #compulsory/optional
    department=models.ForeignKey(tblbusinesssubjectdept,on_delete=models.CASCADE)
    status= models.BooleanField()

    def __unicode__(self):
        return '%s %s %s'%(self.subject,self.subject_code,self.status)





class tblcognitivegrade(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
    subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)
    start = models.IntegerField()
    end = models.IntegerField()
    grade=models.CharField(max_length=40)
    remark=models.CharField(max_length=40)

    def __unicode__(self):
        return '%s %s %s'%(self.start,self.grade,self.remark)


class tblaffectivegrade(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
    subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)
    vrange = models.CharField(max_length=75)
    remark=models.CharField(max_length=40)

    def __unicode__(self):
        return '%s %s'%(self.vrange,self.remark)


class tblpsychomotivegrade(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
    subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)
    vrange = models.CharField(max_length=75)
    remark=models.CharField(max_length=40)

    def __unicode__(self):
        return '%s %s'%(self.vrange,self.remark)


class tblassesmentout(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
    reportsheet = models.CharField(max_length=15)
    score  = models.CharField(max_length=5,default=0)