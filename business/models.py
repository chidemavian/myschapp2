from django.db import models

from platformadministrators.models import * 

from platformowners.mixin import FileCleanupMixin



class tblschool(FileCleanupMixin, models.Model): #school name
	platformadmin = models.ForeignKey(tblplatformadministrators,on_delete=models.CASCADE)
	business_type = models.ForeignKey(tblplatformclient,on_delete=models.CASCADE)
	name =models.CharField(max_length=500)
	web = models.CharField(max_length=200)
	ig=models.CharField(max_length=50)
	twitter = models.CharField(max_length=40)
	fb= models.CharField(max_length=50)
	youtube=models.CharField(max_length=50)
	school_code=models.CharField(max_length=15)
	school_abbr=models.CharField(max_length=15)
	status= models.BooleanField()

	logo_coloured = models.ImageField(upload_to='school_logo/', null=True,
		blank=True)
	

	logo_black = models.ImageField(upload_to='school_logo/', null=True,
		blank=True)

	def __unicode__(self):
		return '%s %s %s'%(self.name,self.web,self.status)

tblschool.setup_file_cleanup()



class tblbusinessterms(models.Model): #term names
	school=models.ForeignKey(tblschool,on_delete=models.CASCADE)
	systemadmin = models.ForeignKey(tblplatformadministrators,on_delete=models.CASCADE)
	term = models.ForeignKey(tblplatformterms,on_delete=models.CASCADE)
	term_alias= models.CharField(max_length=20)


	def __unicode__(self):
		return '%s %s %s'%(self.term,self.systemadmin,self.branch)




class tblbranch(models.Model): #branches
	address = models.CharField(max_length=300)
	company=models.ForeignKey(tblschool,on_delete=models.CASCADE)
	branch_code=models.CharField(max_length=40)	
	phone= models.CharField(max_length=11)
	status = models.BooleanField(max_length=300)
	def __unicode__(self):
		return '%s %s %s'%(self.address,self.phone,self.status)



class tblbusinesssections(models.Model): #sections
	section=models.ForeignKey(tblplatformsections,on_delete=models.CASCADE)
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	status = models.BooleanField()

	def __unicode__(self):
		return '%s %s %s'%(self.section.section,self.branch,self.status)



class tblbusinessapp(models.Model): #servie
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	systemadmin = models.ForeignKey(tblplatformadministrators,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	app = models.ForeignKey(tblplatformapps,on_delete=models.CASCADE)

	def __unicode__(self):
		return '%s %s %s'%(self.app,self.systemadmin,self.branch)



class tblbusinesssubsections(models.Model): #subsections
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	subsection=models.ForeignKey(tblplatformsubsections,on_delete=models.CASCADE)
	status = models.BooleanField()


	def __unicode__(self):
		return '%s %s %s'%(self.branch,self.subsection,self.section)




class tblbusinessstream(models.Model): #stream names
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)
	stream=models.ForeignKey(tblplatformstreams,on_delete=models.CASCADE)
	stream_alias = models.CharField(max_length=20)
	status= models.BooleanField()
	def __unicode__(self):
		return '%s %s %s'%(self.section,self.stream_alias,self.status)




class tblbusinesssubjectdept(models.Model): #subject departments
	department = models.ForeignKey(tblplatformsubjectdept,on_delete=models.CASCADE)
	systemadmin = models.ForeignKey(tblplatformadministrators,on_delete=models.CASCADE)
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)	
	status= models.BooleanField()
	def __unicode__(self):
		return '%s %s %s'%(self.department,self.branch,self.status)





class tblbusinessaffective(models.Model): #affective domains
	platformowner=models.ForeignKey(tblplatformadministrators,on_delete=models.CASCADE)
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	affective = models.CharField(max_length=50)
	affective_code = models.CharField(max_length=50)
	status = models.BooleanField()


	def __unicode__(self):
		return '%s %s %s'%(self.affective,self.status,self.affective_code)


class tblbusinessaffectivemaxscore(models.Model): #affective domains
	domain=models.ForeignKey(tblplatformdomain,on_delete=models.CASCADE)
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	max_score = models.CharField(max_length=50)


	def __unicode__(self):
		return '%s %s'%(self.max_score,self.branch)




class tblbusinesspsychomotive(models.Model): #psychomotive domains
	platformowner=models.ForeignKey(tblplatformadministrators,on_delete=models.CASCADE)
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	psychomotive = models.CharField(max_length=20)
	psychomotive_code = models.CharField(max_length=20)
	status = models.BooleanField()

	def __unicode__(self):
		return '%s %s %s'%(self.psychomotive,self.status,self.psychomotive_code)


 

class tblbusinesscognitivegradingsystem(models.Model):
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)
	remarks = models.CharField(max_length=20)
	grade = models.CharField(max_length=20)	
	status= models.BooleanField()
	def __unicode__(self):
		return '%s %s %s'%(self.section,self.branch,self.status)

class tblbusinessothergradingsystem(models.Model):
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	subsection=models.ForeignKey(tblbusinesssubsections,on_delete=models.CASCADE)
	high = models.CharField(max_length=20)
	low = models.CharField(max_length=20)	
	status= models.BooleanField()
	def __unicode__(self):
		return '%s %s %s'%(self.section,self.branch,self.status)


class tblbusinessassessment(models.Model):
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	assessment=models.CharField(max_length=50)
	section=models.ForeignKey(tblbusinesssections,on_delete=models.CASCADE)
	max_in = models.CharField(max_length=20)
	score = models.CharField(max_length=20,default=0)
	assessment_status= models.BooleanField()
	reportsheet = models.CharField(max_length=20)
	def __unicode__(self):
		return '%s %s %s'%(self.assessment,self.max_in,self.assessment_status)



class tblsystemsubjects(models.Model): #move to platformowner app
	# section=models.ForeignKey(tblsections)
	subject=models.CharField(max_length=40)
	section_code=models.CharField(max_length=40)
	code= models.CharField(max_length=40)

	def __unicode__(self):
		return '%s %s %s'%(self.section,self.subject,self.code)




class tblaccountDetails(models.Model):
	company=models.ForeignKey(tblbranch,on_delete=models.CASCADE) #use tblbranch instaed
	account=models.CharField(max_length=40)
	bank = models.CharField(max_length=10)
	code= models.CharField(max_length=40)

	def __unicode__(self):
		return '%s %s %s'%(self.company,self.bank,self.code)


		



class tblvas(models.Model):
	company=models.ForeignKey(tblbranch,on_delete=models.CASCADE) #use tblbranch instaed
	systemadmin  = models.ForeignKey(tblplatformadministrators,on_delete=models.CASCADE)
	ux= models.BooleanField()
	otp= models.BooleanField()
	sms= models.BooleanField()
	email= models.BooleanField()
	

	def __unicode__(self):
		return '%s %s %s'%(self.email,self.otp,self.partner)

