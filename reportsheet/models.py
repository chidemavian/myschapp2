from django.db import models



from business.models import *
from student.models import *
from setup.models import *






class tblStudentAcademicRecord(models.Model):
    branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
    student=models.ForeignKey(tblstudents,on_delete=models.CASCADE)
    admitted_session = models.CharField(max_length=25)
    term = models.CharField(max_length=20)
    admitted_class = models.CharField(max_length=25)
    admitted_arm = models.CharField(max_length=25)
    dayboarding = models.CharField(max_length=25)
    gone = models.BooleanField()
    subclass = models.CharField(max_length = 15)
    CBT=models.BooleanField(default=False)

    first_term=models.BooleanField(default=False)
    second_term=models.BooleanField(default=False)
    third_term=models.BooleanField(default=False)


    days_open = models.IntegerField(default=0)
    days_present = models.IntegerField(default=0)
    days_absent = models.IntegerField(default=0)
    next_term_start = models.DateField(default='2025-02-02')

    position_stream = models.CharField(max_length=10, default='N/A')
    position_klass = models.CharField(max_length = 10, default = 'N/A')


    stu_ave_mid = models.DecimalField(decimal_places=2, max_digits=5, default=0)
    stu_ave_end = models.DecimalField(decimal_places=2, max_digits=5, default=0)


    class_ave_mid  = models.DecimalField(decimal_places=2, max_digits=5, default=0)
    class_ave_end = models.DecimalField(decimal_places=2, max_digits=5, default=0)

    grade_mid =models.CharField(max_length = 10, default = 'N/A')
    grade_end =models.CharField(max_length = 10, default = 'N/A')


    teacher_comment_mid  = models.CharField(max_length=3000, default='N/A')
    teacher_comment_end = models.CharField(max_length=3000, default='N/A')

    principal_comment_mid = models.CharField(max_length =3000, default='N/A')
    principal_comment_end = models.CharField(max_length=3000, default='N/A')





    def __unicode__(self):
        return  '%s %s %s %s %s %s' %(self.classAve, self.student.fullname,self.student.admissionno,self.klass,self.arm,self.session)

    def capitalize_sentences(self, text):
        """Helper function to capitalize first letter and after each period."""
        if not text:
            return text

        text = text.strip()
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        capitalized_sentences = [
            s[0].upper() + s[1:] if len(s) > 1 else s.upper()
            for s in sentences
        ]
        formatted_text = '. '.join(capitalized_sentences)
        if text.endswith('.'):
            formatted_text += '.'
        return formatted_text

    def save(self, *args, **kwargs):
        if self.teacher_comment_mid:
            self.teacher_comment_mid = self.capitalize_sentences(self.teacher_comment_mid)
        if self.teacher_comment_end:
            self.teacher_comment_end = self.capitalize_sentences(self.teacher_comment_end)

        if self.principal_comment_mid:
            self.principal_comment_mid = self.capitalize_sentences(self.principal_comment_mid)


        if self.principal_comment_end:
            self.principal_comment_end = self.capitalize_sentences(self.principal_comment_end)

        super().save(*args,**kwargs)



class tblsubjectScores(models.Model):
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	academic_rec = models.ForeignKey(tblStudentAcademicRecord,on_delete=models.CASCADE)
	classroom = models.ForeignKey(tblbusinessstreamrooms,on_delete=models.CASCADE)
	subject = models.CharField(max_length=125, default=0)
	subject_group = models.CharField(max_length=125, default='ALL')
	CBT=models.BooleanField(default=False)


	midterm_data = models.JSONField(default= dict)
	mid_term_score = models.CharField(max_length=8, default=0)#mid term assessment only
	mid_score_100 = models.CharField(max_length=5, default=0)#mid term scaled to 100


	endterm_data = models.JSONField(default= dict)
	end_term_score = models.CharField(max_length=8, default=0) #end term assessment onlt
	term_score = models.DecimalField(max_digits=6,decimal_places=2)# end_term_score + mid_term_score



	grade_midterm = models.CharField(max_length=3, default= 'N/A')
	grade_endterm = models.CharField(max_length=3, default= 'N/A')

	remarks_mid = models.CharField(max_length=50, default='N/A')
	remarks_end = models.CharField(max_length=50, default='N/A')

	subject_comment_mid  = models.CharField(max_length=3000, default='N/A')
	subject_comment_end = models.CharField(max_length=3000, default='N/A')


	subject_avg_mid = models.DecimalField(decimal_places=2, max_digits=4, default=0, editable=False)
	subject_avg_end = models.DecimalField(decimal_places=2, max_digits=4, default=0, editable=False)


	subject_position_mid = models.CharField(max_length=10, default='N/A')
	subject_position_end = models.CharField(max_length=10, default='N/A')


	subject_teacher = models.CharField(max_length=200)
	annual_avg = models.DecimalField(decimal_places=2, max_digits=4, default=0, editable=False)



	def __unicode__(self):
		return '%s %s %s' %(self.subject,self.remarks,self.end_term_score)


	def capitalize_sentences(self, text):
		if not text:
			return text

		text = text.strip()
		sentences = [s.strip() for s in text.split('.') if s.strip()]
		capitalized_sentences = [s[0].upper() + s[1:] if len(s) > 1 else s.upper() for s in sentences]
		formatted_text = '. '.join(capitalized_sentences)
		if text.endswith('.'):
			formatted_text += '.'
		return formatted_text


	def save(self, *args, **kwargs):
		if self.subject_comment_mid:
			self.subject_comment_mid = self.capitalize_sentences(self.subject_comment_mid)
		if self.subject_comment_end:
			self.subject_comment_end = self.capitalize_sentences(self.subject_comment_end)

		super().save(*args,**kwargs)


class AffectiveSkill(models.Model):
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	academic_rec = models.ForeignKey(tblStudentAcademicRecord,on_delete=models.CASCADE)
	affective_data = models.JSONField(default= dict)
	status = models.BooleanField(default=False)

	def __unicode__(self):
		return '%s' %(self.affective_data)


class PsychomotorSkill(models.Model):
	branch=models.ForeignKey(tblbranch,on_delete=models.CASCADE)
	academic_rec = models.ForeignKey(tblStudentAcademicRecord,on_delete=models.CASCADE)
	psycho_data = models.JSONField(default= dict)
	status = models.BooleanField(default=False)

	def __unicode__(self):
		return '%s' %(self.psycho_data)




class tblStudentAnnualRecord(models.Model):
    branch = models.ForeignKey(tblbranch, on_delete=models.CASCADE)
    annual_acaderec = models.ForeignKey(tblStudentAcademicRecord, on_delete=models.CASCADE)
    session = models.CharField(max_length=25)

    stu_ave_annual = models.DecimalField(decimal_places=2, max_digits=5, default=0)
    class_ave_annual = models.DecimalField(decimal_places=2, max_digits=5, default=0)

    grade_annual = models.CharField(max_length=10, default='N/A')
    annual_comment = models.CharField(max_length=400)

    def __str__(self):
        return f"{self.annual_acaderec} - {self.session} ({self.grade_annual})"


