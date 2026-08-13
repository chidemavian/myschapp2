# Create your views here.
from django.core.serializers.json import json
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse, HttpResponseRedirect, Http404
from django.shortcuts import render, get_object_or_404





from platformowners.utils import *
from student.forms import *
from student.models import *
from reportsheet.utils import *
from setup.models import *
from reportsheet.models import *
import datetime
import xlwt

from django.conf import settings


# #from student.utils import render_to_pdf, render_to_xls
# from sysadmin.admin import *
# from academics.models import *
# from sysadmin.models import *
# from datetime import date
# import random



def welhome(request):

    if  "userid" in request.session:
        varuser=request.session['userid']
        user = ratifyuser(varuser)

        return render(request,'student/wel.html',{
            'varuser':user['varuser'],
            'company':user['company'],
            'pincode':user['pincode']})

    else:
        return HttpResponseRedirect('/login/')




def unauthorised(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)
        msg = "YOU AREN'T AUTHORISED TO SEE THIS PAGE"
        return render(request,'student/unauthorised.html',{'varuser':user['varuser'],
            'company':user['company'],'msg':msg})
    else:
        return HttpResponseRedirect('/login/')

# return render(request,'student/selectloan.html',{'msg':msg})

def autocomplete(request):
    term = request.GET.get('term')
    #p =  request.GET.get('query')
    #print p
    qset = tblstudents.objects.filter(fullname__contains=term,admitted_session = sessi,gone = False)[:10]

    suggestions = []
    for i in qset:
        suggestions.append({'label': '%s :%s :%s :%s ' % (i.admissionno, i.fullname,i.admitted_class,i.admitted_arm), 'admno': i.admissionno,'name':i.fullname,'klass':i.admitted_class,'arm':i.admitted_arm})
    return suggestions


def index(request):
    return render(request,'student/base.html', {})



def wecl(request): #js 3 to ss 1
    if  "userid" in request.session:

          varuser=request.session['userid']

          oldsession = '2022/2023'
          sessionnew = '2023/2024'

          subklass='Science'
          arm='SCIENCE'

          llist=['BFC/21/0240/2869','BFC/21/0268/2892','BFC/21/0242/4607','BFC/22/0379/7128',
          'BFC/21/0262/5146','BFC/21/0231/3933','BFC/21/0245/7738','BFC/21/0275/8889',
          'BFC/21/0249/3146','BFC/21/0287/0466','BFC/21/0385/9007','BFC/21/0237/2562','BFC/21/0373/6247',
          'BFC/21/0369/3025','BFC/21/0246/1874','BFC/21/0218/7348','BFC/22/0373/2064']


          for jn in llist:
            kk = tblstudents.objects.get(admitted_session=oldsession,gone=0,admissionno=jn )

            tblstudent(birth_date= kk.birth_date,
                admitted_session = sessionnew,
                first_term = True,
                second_term = True,
                third_term = True,
                firstname = kk.firstname,
                surname = kk.surname,
                othername = kk.othername,
                address = kk.address,
                sex = kk.sex,
                birth_place = kk.birth_place,
                state_of_origin =kk.state_of_origin,
                lga = kk.lga,
                fathername =kk.fathername,
                fatheraddress = kk.fatheraddress,
                fathernumber = kk.fathernumber,
                fatheroccupation =kk.fatheroccupation,
                fatheremail = kk.fatheremail,
                prev_school =kk.prev_school,
                prev_class = kk.prev_class,
                admitted_class = 'SS 1',
                admitted_arm = arm,
                admissionno = kk.admissionno,
                house = kk.house,
                dayboarding = kk.dayboarding,
                subclass = subklass,
                userid = varuser,
                studentpicture = kk.studentpicture).save() #takenote



            newstu = tblstudents.objects.get(admitted_session=sessionnew,gone=0,admissionno=jn)


            terrm = ['First', 'Second', 'Third']
            for term in terrm:
                StudentAcademicRecord(student=newstu,term=term,session=sessionnew).save()

                co = StudentAcademicRecord.objects.get(student=newstu, term = term)

                AffectiveSkill(academic_rec=co).save()
                PsychomotorSkill(academic_rec=co).save()

               #counts no of subjects
                P = Subject.objects.filter(category = subklass).count()
                P = P+1
                for n in range (1,P):
                    sub = Subject.objects.get(category = subklass, num = n)
                    if sub.category2 == 'Compulsory':

                        SubjectScore(academic_rec = co,
                            subject = sub.subject,
                            num = n,
                            klass = newstu.admitted_class,
                            session = sessionnew,
                            arm = newstu.admitted_arm,
                            term = term).save()

      # Migrationhistory.objects.all().delete()

    succ = "Successful !!!"
    return render(request,'student/wel.html',{'varuser':varuser})





def weluu(request): #delete reg
    term=['First','Second','Third']
    admissionno='BFC/22/0420/4814'

    k = tblstudents.objects.get(admissionno=admissionno)
    for t in term:
        p=StudentAcademicRecord.objects.filter(student=k,term=t)
        score= SubjectScore.objects.filter(academic_rec=p)
        affec=AffectiveSkill.objects.filter(academic_rec=p)
        psy= PsychomotorSkill.objects.filter(academic_rec=p)

        p.delete()
        score.delete()
        affec.delete()
        psy.delete()

    k.delete()


def welcd(request): #swap classroom for second and third term


    terrm=['First','Second','Third']

  # for kj in armss:
    gh =tblstudents.objects.all()
    for k in gh:
      k.surname.lower()
      k.save()
      k.firstname.lower()
      k.save()
      k.othername.lower()
      k.save()


def wwelsbj(request): #assign sub

    armss=['COMMERCIAL','SCIENCE','ART']
    terrm=['First','Second','Third']

  # for kj in armss:
    gh =tblstudents.objects.filter(admitted_session='2022/2023',admitted_arm='SCIENCE',gone =0)
    nb = Subject.objects.get(category='Science',subject='AGRICULTURAL SCIENCE')

    for k in gh:
      for tt in terrm:
        vg = StudentAcademicRecord.objects.get(student=k,term = tt)
        try:
          SubjectScore.objects.get(term=tt,subject='AGRICULTURAL SCIENCE',academic_rec=vg)
        except:
          SubjectScore(academic_rec = vg,
            subject = 'AGRICULTURAL SCIENCE',
            num = nb.num,
            klass = k.admitted_class,
            session = '2022/2023',
            arm = k.admitted_arm,
            term = tt).save()

def wwelels(request): #assign TD


    terrm=['First','Second','Third']

    km =[ 'BFC/21/0348/5380','BFC/21/0290/7363','BFC/21/0307/3616',
          'BFC/21/0304/6985','BFC/22/0371/0405']

    for m in km :
      k =tblstudents.objects.get(admitted_session='2022/2023',
        admissionno=m,
        admitted_class='SS 1',
        admitted_arm='SCIENCE',
        gone =0)

      nb = Subject.objects.get(category='Science',subject='T.D')

      for tt in terrm:
        vg = StudentAcademicRecord.objects.get(student=k,term = tt)
        try:
          SubjectScore.objects.get(term=tt,subject='T.D',academic_rec=vg)
        except:
          SubjectScore(academic_rec = vg,
            subject = 'T.D',
            num = nb.num,
            klass = k.admitted_class,
            session = '2022/2023',
            arm = k.admitted_arm,
            term = tt).save()


def wwelkat(request): #assign catering

    terrm=['First','Second','Third']

    km =[
            #comm
              # 'BFC/21/0065/3371',
              # 'BFC/21/0067/6480',
              'BFC/21/0068/8925',
              # 'BFC/21/0078/5227',
              # 'BFC/21/0073/6669',
              # 'BFC/21/0074/1433',
              # 'BFC/21/0076/4338',


            ]

    subject = 'AGRICULTURAL SCIENCE'

    for m in km :
      k =tblstudents.objects.get(admitted_session='2022/2023',
        admissionno=m,
        gone =0)

      if k.admitted_arm == 'COMMERCIAL':
        kat= 'Commercial'
      elif k.admitted_arm == 'SCIENCE':
        kat = 'Science'


      nb = Subject.objects.get(category=kat,subject=subject)

      for tt in terrm:
        vg = StudentAcademicRecord.objects.get(student=k,term = tt)
        try:
          SubjectScore.objects.get(term=tt,subject=subject,academic_rec=vg)
        except:
          SubjectScore(academic_rec = vg,
            subject = subject,
            num = nb.num,
            klass = k.admitted_class,
            session = '2022/2023',
            arm = k.admitted_arm,
            term = tt).save()


def wwelsub(request): #sync subclass with arm

    armss=['COMMERCIAL','SCIENCE','ART']
    terrm=['First','Second','Third']

    for kj in armss:
      gh =tblstudents.objects.filter(admitted_session='2022/2023',admitted_arm=kj,gone =0)

      for k in gh:
        if kj == 'ART':
          k.subclass='Art'

        elif kj == 'SCIENCE':
          k.subclass='Science'
        elif kj == 'COMMERCIAL':
          k.subclass='Commercial'
        k.save()


        if kj == 'ART':
          nb = Subject.objects.get(category='Art',subject='CRS')
          for tt in terrm:
            vg = StudentAcademicRecord.objects.get(student=k,term = tt)
            try:
              SubjectScore.objects.get(term=tt,subject='CRS',academic_rec=vg)
            except:
              SubjectScore(academic_rec = vg,
                subject = 'CRS',
                num = nb.num,
                klass = k.admitted_class,
                session = '2022/2023',
                arm = k.admitted_arm,
                term = tt).save()


def wwelart(request): #to switch from science to art dept

    gh=['BFC/21/0326/5615',
    'BFC/21/0295/8294',
    'BFC/21/0334/6251',
    'BFC/21/0324/5923',
    'BFC/21/0323/5105',
    'BFC/21/0300/7375',
    'BFC/21/0309/2398',
    'BFC/21/0310/4583',
    'BFC/21/0312/8031',
    'BFC/21/0306/2947',
    'BFC/21/0329/8768',
    'BFC/21/0366/0473',
    'BFC/21/0293/0068',
    'BFC/21/0333/8769',
    'BFC/21/0320/3162',
    'BFC/21/0311/0762',
    'BFC/21/0315/4114',
    'BFC/21/0356/8726',
    'BFC/21/0297/7290']

    terrm=['First','Second','Third']

    for k in gh:
      dlp = tblstudents.objects.get(admissionno=k,
        admitted_class='SS 1',
        admitted_session='2022/2023',
        gone=0)

      dlp.admitted_arm='ART'
      dlp.save()

      for tt in terrm:
        vg = StudentAcademicRecord.objects.get(student=dlp,term = tt)
        vg.arm='ART'
        vg.save()

        ss = SubjectScore.objects.filter(academic_rec=vg, term = tt).delete()

        P = Subject.objects.filter(category = 'Art').count()
        P = P+1
        for n in range (1,P):
            sub = Subject.objects.get(category = 'Art', num = n)
            if sub.category2 == 'Compulsory':
                SubjectScore(academic_rec = vg,
                  subject = sub.subject,
                  num = n,
                  klass = 'SS 1',
                  session = '2022/2023',
                  arm = 'ART',
                  term = tt).save()




def wwelcommerce(request): #to switch from science to art dept

    gh=['BFC/21/0319/7580',
    'BFC/21/0346/4635',
    'BFC/21/0321/1299',
    'BFC/21/0342/6182',
    'BFC/21/0358/9678',
    'BFC/21/0344/8323',
    'BFC/21/0301/5308',
    'BFC/21/0355/2476']

    terrm=['First','Second','Third']

    for k in gh:
      dlp = tblstudents.objects.get(admissionno=k,
        admitted_class='SS 1',
        admitted_session='2022/2023',
        gone=0)

      dlp.admitted_arm='COMMERCIAL'
      dlp.save()

      for tt in terrm:
        vg = StudentAcademicRecord.objects.get(student=dlp,term = tt)
        vg.arm='COMMERCIAL'
        vg.save()

        ss = SubjectScore.objects.filter(academic_rec=vg, term = tt).delete()

        P = Subject.objects.filter(category = 'Commercial').count()
        P = P+1
        for n in range (1,P):
            sub = Subject.objects.get(category = 'Commercial', num = n)
            if sub.category2 == 'Compulsory':
                SubjectScore(academic_rec = vg,
                  subject = sub.subject,
                  num = n,
                  klass = 'SS 1',
                  session = '2022/2023',
                  arm = 'COMMERCIAL',
                  term = tt).save()


def wellp(request): #check doeble reg

    k = tblstudents.objects.filter(admitted_session='2021/2022')
    st=[]
    for h in k:
      fn = h.fullname
      nt = tblstudents.objects.filter(fullname=fn).count()
      if nt>1:
        adm=h.admissiono
        st.append(adm)

    msg =st
    return render(request,'student/selectloan.html',{'msg':msg})





def welbn(request):
    k =['ACCOUNTING', 'CRS','FINE ART', 'GOVERNMENT']
    # k =['ACCOUNTING', 'COMMERCE', 'CRS','FINE ART', 'GOVERNMENT']
    for k in k:
      g= Subject.objects.get(category='Science', subject=k)
      g.delete()

def welbn(request): #renumber num
    g= Subject.objects.get(category='Science', num=18, subject='FOOD NUTRITION', category2='Optional')
    g.num=15
    g.save()


def welp(request): #rewrite admission no
  k = tblstudents.objects.filter(gone=False, admitted_session='2021/2022')
  for  j in k:

    k = random.randint(0,9)
    y = random.randint(0,9)
    x = random.randint(0,9)
    z = random.randint(0,9)
    a = random.randint(0,9)

    pin =  str(k) + str(y) + str(x) + str(z)
    A,B,C = j.admissionno.split('/')
    kk = 'BFC/%s/%s/%s/%s'%(A,B,C,pin)
    j.admissionno=kk
    j.save()

def welbu(request): #rewrite subject label
    g= Subject.objects.get(category='Science',
      subject='F/MATHS',
      category2='Compulsory')
    g.subject= 'FURTHER MATHS'
    g.save()

    st = subjectteacher.objects.filter(session='2021/2022',subject='F/MATHS').update(subject='FURTHER MATHS')
    sc = SubjectScore.objects.filter(subject='F/MATHS').update(subject='FURTHER MATHS')


def welb(request): #reportsheet calc
  k1=['JS 1', 'JS 2','JS 3']
  a1 =['A','B','C']
  k2=['SS 1', 'SS 2','SS 3']
  a2=['SCIENCE','COMMERCIAL','ART']
  session='2021/2022'
  term='Second'
  for klass in k1:
    for arm in a1:
      ttt =tblstudents.objects.filter(admitted_class=klass,admitted_arm=arm)
      for s in ttt:
        admno=s.admissiono
        sa=studentaveragemid(admno,term,session,klass,arm)

      sub=subjectaveragemid(term,session,klass,arm) #class stat
      ca=classaveragemid(admno,klass,session,term,arm)#class stat







def handler(request):
    if  "userid" in request.session:

        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:
            form = StudentRegisterForm()

            if request.method == 'POST':
              g=9

            else:
              if user['branch'].company.business_type.id ==1:

                return render(request,'student/register1.html', {
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})

              else:
                return render(request,'student/register.html',{
                      'varuser':user['varuser'],
                      'form': form,
                      'company':user['company'],
                      'pincode':user['pincode']})

        else:
            return HttpResponseRedirect('/admissions/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')


def yess(request):
    if  "userid" in request.session:

        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:
            form = StudentRegisterForm()

            if request.method == 'POST':
                e_mail=request.POST['pemail']
                p=tblparents.objects.filter(branch=use['branch'],e_mail=e_mail)
                if p.count()==1:
                    p=p.get()

                else:

                    return HttpResponseRedirect('/welcome')

            else:
              if user['branch'].company.business_type.id ==1:

                return render(request,'student/parent1.html', {
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})

              else:
                return render(request,'student/register.html',{
                      'varuser':user['varuser'],
                      'form': form,
                      'company':user['company'],
                      'pincode':user['pincode']})
        else:
            return HttpResponseRedirect('/admissions/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')



def yesno(request):
    if  "userid" in request.session:

        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:
            form = StudentRegisterForm()

            if request.method == 'POST':
              g=9

            else:
              if user['branch'].company.business_type.id ==1:

                return render(request,'student/yesno.html', {
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})

              else:
                return render(request,'student/register.html',{
                      'varuser':user['varuser'],
                      'form': form,
                      'company':user['company'],
                      'pincode':user['pincode']})
        else:
            return HttpResponseRedirect('/admissions/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')


def noh(request):

    if  "userid" in request.session:
        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:


        	if request.method == 'POST':
        		form = parentForm(request.POST, request.FILES)
        		if form.is_valid() == False:

        			firstname = form.cleaned_data['firstname']
        			firstname=firstname.lower()

        			surname = form.cleaned_data['surname']
        			surname=surname.lower()

        			othername =  form.cleaned_data['othername']
        			othername=othername.lower()

        			address = form.cleaned_data['address']

        			fatherphone = form.cleaned_data['fatherphone']
        			e_mail = form.cleaned_data['e_mail']
        			motherphone=  form.cleaned_data['motherphone']
        			parentpix=  form.cleaned_data['parentpicture']


        			if parentpix is None:
        				parentpix = ''
                #parentpix = 'studentpix/user.png'
        			else:
        				parentpix = request.FILES['parentpicture']

        			if tblparents.objects.filter( branch= user['branch'],e_mail= e_mail).count()  > 0:
        				msg = "Email already in use"



        			else:
        				tblparents( branch=user['branch'],surname = surname,firstname = firstname,
        					  othername = othername, address = address,fathernumber = fatherphone,
        					  mothernumber = motherphone, e_mail = e_mail,picture = parentpix,
        					  parentcode = generate_code(), parent_status = 1).save()

        				msg = 'Successful'

        			return render(request,'student/success2.html',{'msg':msg,'email':e_mail} )

        		else:
        			msg = 54
        			return render(request,'student/success2.html',{'msg':msg} )



        	else:
        		if user['branch'].company.business_type.id ==1:

        		  form = parentForm()

        		  return render(request,'student/parent.html',{
        		        'varuser':user['varuser'],
        		        'form': form,
        		        'company':user['company'],
        		        'pincode':user['pincode']})

        		else:
        			return render(request,'student/register.html',{
        		        'varuser':user['varuser'],
        		        'form': form,
        		        'company':user['company'],
        		        'pincode':user['pincode']})
        else:
            return HttpResponseRedirect('/admissions/unauthorised/')
    else:
    	return HttpResponseRedirect('/login/')


def oyes(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:
            if request.method == 'POST':
                e_mail = request.POST['email']
                parent = tblparents.objects.filter( e_mail = e_mail)
                if parent.count() == 1:
                    parent = parent.get()
                    form = StudentRegisterForm()

                    return render(request,'student/regstudent.html',{
    			        'varuser':user['varuser'],
    			        'company':user['company'],
    			        'pincode':user['pincode'],
    			        'form':form,
    			        'cur_session':user['sessions'],
    			        'parent':parent,'p_email':e_mail})
                else:
                    msg='Invalid email'
                    return render(request,'student/selectloan_admission.html',{'msg':msg,'varuser':user['varuser'],
                      'company':user['company']})
            else:
                return HttpResponseRedirect('/welcome/')
        else:
            return HttpResponseRedirect('/admissions/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')

@csrf_exempt
def loadklass(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)

                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                data = []
                kk = []
                kk2 = []


                sss = user['admin']
                psec=tblplatformsections.objects.all()
                bsec = tblbusinesssections.objects.filter(branch=user['branch'])
                bstr = tblbusinessstream.objects.filter(branch= user['branch'])
                for j in bstr:
                	kk.append(j.stream_alias)

                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def loadarm(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)

                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                data = []
                kk = []

                bstr = tblbusinessstream.objects.get(branch= user['branch'],stream_alias=state)
                bstrm = tblbusinessstreamrooms.objects.filter(branch= user['branch'],stream=bstr)




                for j in bstrm:
                	kk.append(j.room)

                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def loadsubgrp(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)

                post = request.POST.copy()
                acccode = post['userid']
                klass,arm=acccode.split(":")

                # state = acccode
                # data = []
                kk = []

                bstr = tblbusinessstream.objects.get(branch= user['branch'],stream_alias=klass)
                bstrm = tblbusinessstreamrooms.objects.filter(branch= user['branch'],stream=bstr,room=arm)

                for j in bstrm:
                	kk.append(j.department.department.dept)

                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')




@csrf_exempt
def sessionn(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)

                post = request.POST.copy()
                acccode = post['userid']
                klass,arm=acccode.split(":")

                state = acccode
                data = []
                kk = []

                css= tblcurrentsession.objects.filter(branch= user['branch'])
                if css.count() ==0:
                	kk.append("-----")
                else:
                	css=css[-1]
                	for j in css:
                		kk.append(j.room)

                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def registern(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:
            if request.method == 'POST':


                form = StudentRegisterForm(request.POST, request.FILES)
                if form.is_valid() == False:
                    parent = request.POST['p_email']
                    birth_date= form.cleaned_data['birth_date']
                    admitted_session = form.cleaned_data['admitted_session']

                    firstname = form.cleaned_data['firstname'].lower()
                    surname = form.cleaned_data['surname'].lower()
                    # surname1=surname1.lower()

                    othername =  form.cleaned_data['othername'].lower()
                    # othername=othername1.lower()

                    address = form.cleaned_data['address']
                    gender = request.POST['gender']

                    admitted_class = request.POST['klass']
                    admitted_arm = request.POST['arm']
                    admissionno = form.cleaned_data['admissionno']
                    house = form.cleaned_data['house']
                    dayboarding = request.POST['dayboarding']
                    subclass = request.POST['subgrp']
                    rfile = form.cleaned_data['studentpicture']


                    if rfile is None:
                        # studentpicture = ''
                        studentpicture = 'studentpix/user.png'
                    else:
                        studentpicture = request.FILES['studentpicture']


                    par = tblparents.objects.filter(e_mail=parent)

                    if par.count()==1:
                        par = par.get()

                    else:
                        return HttpResponseRedirect('/welcome/')



                    sst = tblstudents.objects.filter(branch=user['branch'], parent = par,
                                admitted_session = admitted_session,
                                admissionno = admissionno)

                    if sst.count()==0:
                        tblstudents(branch=user['branch'], parent = par, firstname = firstname, surname = surname,
                            othername = othername, address = address, gender=gender, admitted_session = admitted_session,
                            birth_date= birth_date, admissionno = admissionno,
                            studentpicture = studentpicture,
                            house=house,gone=0).save()


                    student=sst.get(admissionno=admissionno)


                    sdept= tblplatformsubjectdept.objects.get(dept = subclass)
                    psec=sdept.section.section
                    psec= tblplatformsections.objects.get(section=psec)


                    bstream = tblbusinessstream.objects.get(branch= user['branch'], stream_alias = admitted_class)




                    psubsec = sdept.subsection.subsection
                    psubsec=tblplatformsubsections.objects.get(subsection=psubsec)


                    bsec= tblbusinesssections.objects.get(branch=user['branch'],section= psec)


                    bsubsec= tblbusinesssubsections.objects.get(branch=user['branch'],section=bsec,  subsection= psubsec)



                    bdept= tblbusinesssubjectdept.objects.get(department = sdept, branch= user['branch'], section=bsec, subsection=bsubsec)


                    subjects = tblbusinesssubject.objects.filter(branch=user['branch'],
                     section=bsec, subsection=bsubsec,department=bdept, category='Compulsory', status= 1)


                    streamrom = tblbusinessstreamrooms.objects.get(branch=user['branch'],stream=bstream,room = admitted_arm)


                    today = datetime.datetime.now()
                    tm = today.month

                    if tm == 9 or tm == 10 or tm == 11 or tm == 12:
                        terms=['First','Second','Third']


                    if tm == 1 or tm == 2 or tm == 3 or tm == 4:
                        terms=['Second','Third']


                    if tm == 5 or tm == 6 or tm == 7 or tm == 8:
                        terms=['Third']


                    for term in terms:
                        re= tblStudentAcademicRecord.objects.filter(student=student,admitted_session=admitted_session,term=term,
                            admitted_class=admitted_class,admitted_arm=admitted_arm)

                        if re.count()==0:
                            if term =='First':
                                first_term=1
                                second_term=1
                                third_term=1

                            elif term =='Second':
                                first_term=0
                                second_term=1
                                third_term=1

                            elif term =='Third':
                                first_term=0
                                second_term=0
                                third_term=1

                            tblStudentAcademicRecord(student = student, branch=user['branch'],
                              admitted_session = admitted_session, term =term ,
                                first_term=first_term, second_term= second_term, third_term=third_term,
                              admitted_class=admitted_class, admitted_arm=admitted_arm,
                              dayboarding=dayboarding, subclass =subclass,gone=0).save()



                        re = re.get(term=term)




                        mm={}
                        ee={}
                        aff={}
                        psy={}

                        ppp=tblbusinessassessment.objects.filter(branch= user['branch'],section= bsec)


                        pj=ppp.filter(reportsheet='Mid Term')


                        bn=0
                        for j in pj:
                            ass = f"assessmentM_{bn}"
                            max_in= f"maxscoreM_{bn}"
                            score= f"scoreM_{bn}"
                            ll= { ass:j.assessment,max_in:j.max_in,score:j.score}
                            mm.update(ll)

                            bn+=1



                        pp = ppp.filter(reportsheet='End Term')

                        bn=0
                        for j in pp:
                            ass = f"assessmentE_{bn}"
                            max_in= f"maxscoreE_{bn}"
                            score= f"scoreE_{bn}"
                            el= { ass:j.assessment,max_in:j.max_in,score:j.score}
                            ee.update(el)

                            bn+=1

                        for subject in subjects:
                            sbj=subject.subject
                            sj = tblsubjectScores.objects.filter(academic_rec =re,subject = sbj)

                            if sj.count() == 0 :
                                tblsubjectScores(academic_rec =re,subject = sbj, branch=user['branch'],
                                  classroom = streamrom ,   midterm_data = mm, term_score=0,   endterm_data = ee).save()



                        aff_dom = tblbusinessaffective.objects.filter(branch=user['branch'],section=bsec,status = 1 )

                        bn=0
                        for j in aff_dom:
                            affective = j.affective#f"affective_{bn}"
                            dx= { affective:0}
                            aff.update(dx)

                            bn+=1


                        af = AffectiveSkill.objects.filter(academic_rec = re)
                        if af.count() == 0 :
                            AffectiveSkill(academic_rec=re, branch=user['branch'],affective_data=aff).save()





                        dc = tblbusinesspsychomotive.objects.filter(branch=user['branch'],section=bsec, status = 1 )


                        bn=0
                        for j in dc:
                            psycho = j.psychomotive
                            sdx= { psycho:0}
                            psy.update(sdx)

                            bn+=1


                        psy_data = PsychomotorSkill.objects.filter(academic_rec = re)
                        if psy_data.count() ==0:
                             PsychomotorSkill(academic_rec = re, branch=user['branch'],psycho_data=psy).save()


                    return HttpResponseRedirect('/admissions/success/')



                else:
                    return HttpResponseRedirect('/admissions/success/')



            else:
                k= user['branch'].company.business_type

                if k.id ==1:
                    return render(request,'student/register.html',{
                        'varuser':user['varuser'],
                        'form': form,
                        'company':user['company'],
                        'pincode':user['pincode']})
                elif k.id ==2:
                    return HttpResponseRedirect('/welcome/')
        else:
          return HttpResponseRedirect('/admissions/unauthorised/')


    else:
        return HttpResponseRedirect('/login/')


def registerj(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:
          varerr =''
          form = parentForm()
          form = StudentRegistrationForm()
          if request.method == 'POST':
            form = parentForm(request.POST, request.FILES)
            if form.is_valid():
              firstname1 = form.cleaned_data['firstname'].lower()

              surname1 = form.cleaned_data['surname'].lower()

              othername1 =  form.cleaned_data['othername'].lower()

              address = form.cleaned_data['address']

              fathername = form.cleaned_data['fathername']
              fatheraddress = form.cleaned_data['fatheraddress']
              fathernumber =  form.cleaned_data['fathernumber']
              fatheroccupation = form.cleaned_data['fatheroccupation']
              fatheremail = form.cleaned_data['fatheremail']
              return HttpResponseRedirect('/admissions/success/')
            else:
                 return HttpResponseRedirect('/admissions/success/')


          else:
            varerr = "All Fields Are Required"
            return render(request,'student/parent.html',{
                  'varuser':user['varuser'],
                  'form': form,
                  'company':user['company'],
                  'pincode':user['pincode']})
        else:
          return HttpResponseRedirect('/admissions/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getlocal(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                # print acccode
                state = acccode
                #print nation,state
                kk = [] #empty dictionary
                data = LGA.objects.filter(state = state).order_by('lga')
                for p in data:
                    kk.append(p.lga)

                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getadmno(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)
                abbr=user['branch'].company.school_abbr

                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                currr = state.split('/')[0]
                dd = []

                k = random.randint(0,9)
                y = random.randint(0,9)
                x = random.randint(0,9)
                z = random.randint(0,9)
                a = random.randint(0,9)

                pin =  str(k) + str(y) + str(x) + str(z)

                pop = tblstudents.objects.filter(branch=user['branch'],admitted_session=state)
                if pop.count() == 0 :
                    data = 1
                else:
                    data = pop.count()
                    data +=  1
                reg = abbr +"/"+'%s/%.4d/%s'%(currr[2:], data,pin)
                # reg = 'BFC/%s/%.4d/%s'%(currr[2:], data,pin)
                return HttpResponse(json.dumps(reg), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getsubclass(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                data = []
                kk = []
                if subclass.objects.filter(subcode = state):
                  data1 = subclass.objects.filter(subcode = state)
                  for j in data1:
                      data.append(j.classsub)
                else:
                    data.append('Nil')

                for p in data:
                    kk.append(p)
                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')





def editreg(request):
    if  "userid" in request.session:
        email = request.session['userid']

        user = ratifyuser(email)

        if user['admin'] or user['admissions_officer']:
            varerr =''
            if request.method == 'POST':
                birth_date= request.POST['birth_date']
                firstname = request.POST['firstname']
                surname = request.POST['surname']
                othername =  request.POST['othername']
                address = request.POST['address']
                gender = request.POST['gender']
                admissionno = request.POST['admissionno']

                getdetails = tblstudents.objects.get(admissionno = admissionno)


                if 'studentpicture' in request.FILES:
                    photo_file = request.FILES['studentpicture']
                    k1 = str(photo_file.name)
                    j = k1.split('.')[1]   #print k,j

                    if not (j.lower() in ['jpeg','jpg','png','bmp']):
                        photo_file= getdetails.studentpicture


                else:
                    photo_file= getdetails.studentpicture


                getdetails.birth_date=birth_date
                getdetails.firstname=firstname
                getdetails.surname=surname
                getdetails.othername=othername
                getdetails.gender=gender
                getdetails.address=address
                getdetails.studentpicture=photo_file
                getdetails.save()


                 # gda =  tblstudents.objects.get(admissionno = admissionno)
                 #    photo_file = gda.studentpicture



                return HttpResponseRedirect('/admissions/success/')
            else:
                # return render(request,'student/edit_reg.html', {'varuser':email })

                return render(request,'student/edit_reg.html',{
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode'],
                    'cur_session':user['sessions']})


        else:
            return HttpResponseRedirect('/admissions/unauthorised/')


    else:
        return HttpResponseRedirect('/login/')




@csrf_exempt
def getstuinfo(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                # print acccode
                klass,arm = acccode.split('-') #split must be same as whats in html
                kk = []

                term = current_term()


                data = tblStudentAcademicRecord.objects.filter(branch = user['branch'],admitted_session = user['sessions'],
                    admitted_class=klass,
                    admitted_arm=arm,
                    gone = False,term=term)

                if data.count() > 0:

                    for p in data:
                        jn = f"{p.student.surname} {p.student.firstname} {p.student.othername}" + ':'+  p.student.admissionno
                        kk.append(jn)
                else:
                    kk.append('No student found')
                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getstuinfoauto(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                try:
                    klass,arm,stuname,admno = acccode.split(':')
                    data = tblstudents.objects.get(admissionno = admno)

                    return render(request,'student/regform10.html',{'data':data})

                except:
                    msg='Students not found'
                    return render(request,'student/selectloan.html',{'msg':msg})


            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/regform.html',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')




def editparent(request):
    if  "userid" in request.session:
        email = request.session['userid']

        user = ratifyuser(email)

        if user['admin'] or user['admissions_officer']:
            varerr =''
            if request.method == 'POST':
                birth_date= request.POST['birth_date']
                firstname = request.POST['firstname']
                surname = request.POST['surname']
                othername =  request.POST['othername']
                address = request.POST['address']
                gender = request.POST['gender']
                admissionno = request.POST['admissionno']

                getdetails = tblstudents.objects.get(admissionno = admissionno)


                if 'studentpicture' in request.FILES:
                    photo_file = request.FILES['studentpicture']
                    k1 = str(photo_file.name)
                    j = k1.split('.')[1]   #print k,j

                    if not (j.lower() in ['jpeg','jpg','png','bmp']):
                        photo_file= getdetails.studentpicture


                else:
                    photo_file= getdetails.studentpicture


                getdetails.birth_date=birth_date
                getdetails.firstname=firstname
                getdetails.surname=surname
                getdetails.othername=othername
                getdetails.gender=gender
                getdetails.address=address
                getdetails.studentpicture=photo_file
                getdetails.save()


                 # gda =  tblstudents.objects.get(admissionno = admissionno)
                 #    photo_file = gda.studentpicture



                return HttpResponseRedirect('/admissions/success/')
            else:
                return render(request,'student/edit_parent.html', {'varuser':email })

        else:
            return HttpResponseRedirect('/admissions/unauthorised/')


    else:
        return HttpResponseRedirect('/login/')





def studentreport(request):
    if  "userid" in request.session:
        email = request.session['userid']

        user = ratifyuser(email)





        ff={   'varuser':user['varuser'],
                'company':user['company'],
                'pincode':user['pincode'],
                'session':user['sessions']}



        if user['admin'] or user['admissions_officer']:

            if request.method == 'POST':

                session= request.POST['sessions']
                klass= request.POST['klass']
                arm = request.POST['arm']
                dayboarding = request.POST['dayboarding']
                filtermethod = request.POST['filtermethod']


                ff.update({'session':session})

                if 'excelfile' in request.POST:
                    excelfile = request.POST['excelfile']
                else:
                    excelfile=0

                # return render(request,'student/success2.html', {'msg':excelfile})

                term = current_term()


                student = tblStudentAcademicRecord.objects.filter(branch=user['branch'],
                    admitted_session = session,
                    term=term,
                    dayboarding=dayboarding,
                    gone = False).select_related('student').order_by('student__surname')

                if filtermethod == 'stream':
                   student = student.filter( admitted_class = klass)
                   ff.update({'disclass':klass})

                   ff.update({'students_list':student})

                   return render(request,'student/student_list3.html', ff)


                elif filtermethod == 'Classroom':
                    student = student.filter(admitted_class = klass,admitted_arm = arm)

                    ff.update({'disclass':klass,'disarm':arm})


                ff.update({'students_list':student})


                if excelfile == 'on':

                    response = HttpResponse(content_type="application/ms-excel")
                    response['Content-Disposition'] = 'attachment; filename=studentlist.xls'
                    wb = xlwt.Workbook()
                    ws = wb.add_sheet('studentlist')
                    ws.write(0, 4, user['company'].company.name)
                    ws.write(1, 4, user['company'].address)
                    ws.write(2, 2, '%s %s Student List for %s Session' %(klass,arm, session) )
                    ws.write(3, 0, 'Name')
                    ws.write(3, 1, 'Sex')
                    ws.write(3, 2, 'Admission No')
                    ws.write(3, 3, 'Classroom')
                    ws.write(3, 4, 'House')
                    ws.write(3, 5, 'Day/Boarding')
                    ws.write(3, 6, 'Phone Number')
                    ws.write(3, 7, 'E-Mail')
                    k = 4
                    for jd in student:
                       ws.write(k, 0, f"{jd.student.surname.capitalize()} {jd.student.firstname.capitalize()}  {jd.student.othername.capitalize()}")
                       ws.write(k, 1, jd.student.gender)
                       ws.write(k, 2, jd.student.admissionno)
                       ws.write(k, 3, f"{jd.admitted_class}{jd.admitted_arm}")
                       ws.write(k, 4, jd.student.house)
                       ws.write(k, 5, jd.dayboarding)
                       ws.write(k, 6, jd.student.parent.fathernumber)
                       ws.write(k, 7, jd.student.parent.e_mail)
                       k += 1
                    wb.save(response)
                    return response
                else:
                    return render(request,'student/student_list.html', ff)

            else:

                return render(request,'student/student_list.html',ff)



        else:
            return HttpResponseRedirect('/admissions/unauthorised/')


    else:
        return HttpResponseRedirect('/login/')


##******LETTER*************

def letter(request): #letter_new student
    if  "userid" in request.session:
        email = request.session['userid']

        user = ratifyuser(email)

        if user['admin'] or user['admissions_officer']:


            # st= tblStudentAcademicRecord.objects.filter(gone=0).update(first_term=1,second_term=1,third_term=1)

            if request.method=='POST':
                session=request.POST['session']
                term = request.POST['term']

                if term != 'whole':
                    s,d = session.split('/')
                    s2= s[2:4]


                    st= tblstudents.objects.filter(branch=user['branch'], admissionno__regex =rf'^[^/]+/{s2}/')

                    if term=='First':

                        t = tblStudentAcademicRecord.objects.filter(branch=user['branch'],student__in=st, admitted_session =session,term=term,
                            first_term=1,
                            second_term=1,
                            third_term= 1,
                            gone =0)

                    elif term == 'Second':

                        t = tblStudentAcademicRecord.objects.filter(branch=user['branch'],student__in=st, admitted_session =session,term=term,
                            first_term=0,
                            second_term=1,
                            third_term= 1,
                            gone =0)


                    elif term == 'Third':

                        t = tblStudentAcademicRecord.objects.filter(branch=user['branch'],student__in=st, admitted_session =session,term=term,
                            first_term=0,
                            second_term=0,
                            third_term= 1,
                            gone =0)

                else:
                    t = tblStudentAcademicRecord.objects.filter(branch=user['branch'], admitted_session =session,gone =0)

                t=t.order_by('admitted_class','admitted_arm','student')

                today = datetime.datetime.now()
                date = today.date()
                slt=[]

                for l in t:
                  adm = l.student.admissionno
                  surname=l.student.surname.upper()

                  if l.student.gender == 'Female' or l.student.gender == 'F' :
                    gender = 'her'
                  else:
                    gender='him'
                  kk ={'student':l,'gender':gender,'student':l,'admissionno':adm}

                  slt.append(kk)

                return render(request,'student/letter_new.html',{'st':slt,'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode'],
                    'date':date,'link':settings.LINK,
                    'session':user['sessions']})

            else:

                term = current_term()

                return render(request,'student/let.html',{'varuser':user['varuser'],
                    'company':user['company'],
                    'term':term,
                    'pincode':user['pincode'],
                    'session':user['sessions']})


        else:
            return HttpResponseRedirect('/admissions/unauthorised/')


    else:
        return HttpResponseRedirect('/login/')



def changeklassroom(request):
    if  "userid" in request.session:
        email = request.session['userid']

        user = ratifyuser(email)

        if user['admin'] or user['admissions_officer']:


            return render(request,'student/changeklass.html',{
                'varuser':user['varuser'],
                'company':user['company'],
                'pincode':user['pincode'],
                'session':user['sessions']})



        else:
            return HttpResponseRedirect('/admissions/unauthorised/')


    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getstudent(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']

                session,klass,arm = acccode.split(':')
                term = current_term()
                data = tblStudentAcademicRecord.objects.filter(branch=user['branch'], admitted_session=session,term=term,admitted_class=klass,admitted_arm=arm,gone=0)

                return render(request,'student/changeklass_ajax.html',{'students_list':data})


            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/regform.html',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def changeklaspop(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']

                vid,session,klass = acccode.split(':')
                term = current_term()
                data = tblStudentAcademicRecord.objects.get(id=vid,branch=user['branch'], admitted_session=session,term=term,admitted_class=klass)
                fv= getbusiness_section(user['branch'],klass)

                ll= tblbusinessstreamrooms.objects.filter(branch=user['branch'],
                    section= fv['bsec'],
                    subsection=fv['bsubsec'],
                    stream=fv['bstr'],
                    status= True)



                return render(request,'student/changeklass_popajax.html',{'students_list':data,'session':session,'klass':klass,'vid':vid,'P':klass[0],'stream':ll})


                if klass[0]=='J':

                    return render(request,'student/changeklass_popajax.html',{'students_list':data,'session':session,'klass':klass,'vid':vid,'P':'J'})

                if klass[0]=='S':
                    return render(request,'student/changeklass_popajaxss.html',{'students_list':data,'session':session,'klass':klass,'vid':vid,'P':'S'})

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/regform.html',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



def changeroom(request,vid):
    if  "userid" in request.session:
        email = request.session['userid']

        user = ratifyuser(email)

        if user['admin'] or user['admissions_officer']:

            if request.method == 'POST':

                session= request.POST['session']
                klass= request.POST['klass']
                arm = request.POST['arm']
                cat = request.POST['category']

                data = tblStudentAcademicRecord.objects.get(branch=user['branch'], id=vid,
                    admitted_session=session,
                    admitted_class=klass)


                current_subjects = tblsubjectScores.objects.filter(academic_rec= data)
                current_subjects_sub = [str(b.subject) for b in current_subjects]


                term = data.term

                student = data.student.id

                student= tblstudents.objects.get(id=student)

                data2=tblStudentAcademicRecord.objects.filter(branch=user['branch'],student=student,
                  admitted_session=session,admitted_class=klass)


                all_subjects = tblsubjectScores.objects.filter(academic_rec__in= data2)





                if term =='First':#all terms
                  tt =['First','Second','Third']

                elif term == 'Second':

                  tt =['Second','Third']


                elif term == 'Third':
                    tt =['Third']


                bb=getbusiness_section(user['branch'],klass)


                if cat == 'S':
                    m=0
                    current_arm= request.POST['current_dept']
                    destination_dep = arm


                    sdept = tblplatformsubjectdept.objects.get(dept = destination_dep, section= bb['psec'], subsection= bb['psubsec'])

                    bdept= tblbusinesssubjectdept.objects.get(branch= user['branch'], department = sdept,
                        section=bb['bsec'], subsection=bb['bsubsec'])


                    classroom = tblbusinessstreamrooms.objects.get(branch=user['branch'], section=bb['bsec'],subsection= bb['bsubsec'],
                                    stream=bb['bstr'],room = arm, department=bdept)


                    destination_subjects = tblbusinesssubject.objects.filter(branch=user['branch'], section=bb['bsec'],subsection=bb['bsubsec'],
                            department=bdept,
                            category='Compulsory',
                            status= 1)

                    destination_subjects_sub= [str(b.subject) for b in destination_subjects]

                    ppp=tblbusinessassessment.objects.filter(branch= user['branch'],section= bb['bsec'])


                    for term in tt:
                        academicrec=data2.get(term=term)
                        s = all_subjects.filter(academic_rec=academicrec)
                        ccv=current_subjects.filter(academic_rec=academicrec)
                        intersect=[]
                        thrash=[]
                        add =[]

                        for p in current_subjects_sub:
                            if p in destination_subjects_sub:
                                intersect.append(p)
                            else:
                                thrash.append(p)
                        d=0

                        for st in destination_subjects_sub:
                            for mm in intersect:

                                if st == mm:
                                    d = d + 1

                            if d < 1:
                              add.append(st)
                            d=0


                        for l in thrash:
                            df = current_subjects.filter(subject=l)
                            if df.count()==1:
                                df=df.get()
                                df.delete()

                        for bb in add:
                            vb = current_subjects.filter(subject=bb)

                            if vb.count() ==0:


                                mm={}
                                ee={}



                                pj=ppp.filter(reportsheet='Mid Term')


                                bn=0
                                for j in pj:
                                    ass = f"assessmentM_{bn}"
                                    max_in= f"maxscoreM_{bn}"
                                    score= f"scoreM_{bn}"
                                    ll= { ass:j.assessment,max_in:j.max_in,score:j.score}
                                    mm.update(ll)

                                    bn+=1



                                pp = ppp.filter(reportsheet='End Term')

                                bn=0
                                for j in pp:
                                    ass = f"assessmentE_{bn}"
                                    max_in= f"maxscoreE_{bn}"
                                    score= f"scoreE_{bn}"
                                    el= { ass:j.assessment,max_in:j.max_in,score:j.score}
                                    ee.update(el)

                                    bn+=1



                                tblsubjectScores(branch=user['branch'],
                                    academic_rec =academicrec,
                                    classroom = classroom,
                                    subject = bb,
                                    term_score = 0,
                                    subject_group = 'ALL',
                                    midterm_data=mm,
                                    endterm_data=ee).save()



                        academicrec.subclass= destination_dep
                        academicrec.admitted_arm=arm
                        academicrec.save()

                        ccv.update(classroom=classroom)



                else:

                    for term in tt:
                        academicrec=data2.get(term=term)
                        academicrec.admitted_arm=arm
                        academicrec.save()

                    m=1

                if m==0:
                    return HttpResponseRedirect('/admissions/changedept/')
                elif m==1:
                    return HttpResponseRedirect('/admissions/changeklassroom/')

            else:

                return render(request,'student/changeklass.html',{
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode'],
                    'session':user['sessions']})



        else:
            return HttpResponseRedirect('/admissions/unauthorised/')


    else:
        return HttpResponseRedirect('/login/')




@csrf_exempt
def changeklasspop(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']

                session,klass,arm = acccode.split(':')
                term = current_term()
                data = tblStudentAcademicRecord.objects.filter(branch=user['branch'], admitted_session=session,term=term,admitted_class=klass,admitted_arm=arm)

                return render(request,'student/changeklass_ajax.html',{'students_list':data})


            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/regform.html',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

def welkm(request): #letter_all student
    t = tblstudents.objects.filter(gone =0)
    stu=[]
    for k in t:
      adm = k.admissionno
      surname=k.surname
      surname=surname.upper()

      if k.sex == 'Female':
        gender = 'her'
      else:
        gender='his'
      kk ={'student':k,'gender':gender,'surname':surname}

      stu.append(kk)
    return render(request,'letter.html',{'st':stu})

##**********WITHDRAW STUDENT BUTTON***************###########
def withdrawstudent(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:
            if request.method == 'POST':
                admissionnoold = request.POST['admissionnoold']
                reason = request.POST['reason']


                today = datetime.datetime.now()
                datewithdrawal = today.today()
                tm = today.month

                if tm == 9 or tm == 10 or tm == 11 or tm == 12:
                    term=['First','Second','Third']
                    t='First'

                if tm == 1 or tm == 2 or tm == 3 or tm == 4:
                    term=['Second','Third']
                    t='Second'


                if tm == 5 or tm == 6 or tm == 7 or tm == 8:
                    term='Third'
                    t='Third'


                student = tblstudents.objects.get(admissionno = admissionnoold)

                stuinfo = tblStudentAcademicRecord.objects.filter(student=student,admitted_session = user['sessions'])



                for term in term:
                    stuinfo1=stuinfo.filter(student=student,term=term).update(gone=True)


                tblwithdrawnstudent(branch=user['branch'],student= student, reason = reason,
                    date_withdrawn = datewithdrawal,admitted_session = user['sessions'], term = t).save()



                return HttpResponseRedirect('/admissions/success/')

            else:
                return render(request,'student/withdraw.html', {'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode'],
                    'session':user['sessions']})
        else:
            return HttpResponseRedirect('/admissions/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def withdrawajax(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                try:
                    klass,arm,stuname,admno = acccode.split(':')
                    data = tblstudents.objects.get(admissionno = admno)

                    return render(request,'student/regform1.html',{'data':data})

                except:
                    msg='Students not found'
                    return render(request,'student/selectloan.html',{'msg':msg})


            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/regform.html',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')





def returngonestudent(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:

            if request.method == 'POST':
                admissiono = request.POST['admissiono']
                reason = request.POST['reason']
                session = request.POST['session']
                term = request.POST['term']
                stu=tblstudents.objects.get(admissionno=admissiono)
                term = current_term()
                current_session = user['sessions']


                if term =='First':#all terms
                  tt =['First','Second','Third']

                elif term == 'Second':

                  tt =['Second','Third']


                elif term == 'Third':
                    tt =['Third']


                if current_session == session:
                    for term in tt:

                        stuinfo= tblStudentAcademicRecord.objects.get(student=stu,
                            admitted_session=user['sessions'],
                            term=term, gone=1)
                        stuinfo.gone=0
                        stuinfo.save()

                tblwithdrawnstudent.objects.get(student=stu,admitted_session = session).delete()
                return HttpResponseRedirect('/admissions/success/')

            else:
                return render(request,'student/returngoneform.html', {
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode'],
                    'session':user['sessions']})
        else:
            return HttpResponseRedirect('/admissions/unauthorised/')

    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def returnajax(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                # print acccode
                klass,arm,stuname,admno = acccode.split(':')
                student = tblstudents.objects.get(admissionno = admno)
                data = tblwithdrawnstudent.objects.filter(student = student)
                if data.count() == 1:
                    data=data.get()
                    aka = tblStudentAcademicRecord.objects.get(student=student,admitted_session=data.admitted_session,term=data.term)
                    return render(request,'student/regform2.html',{'data':aka,'data2':data,'session':data.admitted_session,'term':data.term})

            else:
                gdata = ""
                return render(request,'student/regform2.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'student/regform2.html',{'gdata':gdata})


@csrf_exempt
def getstuinfogonel(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                # print acccode
                klass,arm = acccode.split('-')
                #print klass,arm

                kk = []
                data = tblwithdrawnstudent.objects.filter(branch=user['branch'], klass = klass,arm = arm,admitted_session = currse).order_by('student')
                for p in data:
                    jn = p.student+':'+p.admissionno
                    kk.append(jn)
                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getstuinfogone_ori(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                try:
                    klass,arm,stuname,admno = acccode.split(':')
                    data = tblwithdrawnstudent.objects.get(admissionno = admno)

                    return render(request,'student/regform1.html',{'data':data})

                except:
                    msg='Students not found'
                    return render(request,'student/selectloan.html',{'msg':msg})


            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/regform.html',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getstuinfogone(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                # print acccode
                klass,arm = acccode.split('-') #split must be same as whats in html
                kk = []

                term = current_term()

                data = tblwithdrawnstudent.objects.filter(branch = user['branch'])

                if data.count() > 0:

                    for p in data:
                        jn = p.student.surname + ':'+  p.student.admissionno #use f-strings here
                        kk.append(jn)
                else:
                    kk.append('No student found')
                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')






def withdrawnreport(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)

        if user['admin'] or user['admissions_officer']:
            if request.method == 'POST':
                form = withdrawnreportform(request.POST, request.FILES)
                if form.is_valid():
                    withdrawsession= form.cleaned_data['withdrawsession']
                    student_list = []
                    jclass = Class.objects.all()
                    for klass in jclass:
                        student = Withdrawntblstudents.objects.filter(klass = klass,admitted_session = withdrawsession).order_by('admissionno')
                        stdic = {'klass':klass,'student':student}
                        student_list.append(stdic)
                    #student = tblstudents.objects.filter(admitted_class = klass,admitted_arm = arm,admitted_session = currse,dayboarding = dayboarding).order_by('sex','fullname')
                    #disclass = klass
                    #for u in student_list:
                     #   print u['klass']
                    if form.cleaned_data['excelfile']:
                        response = HttpResponse(content_type="application/ms-excel")
                        response['Content-Disposition'] = 'attachment; filename=withdranw_list.xls'
                        wb = xlwt.Workbook()
                        ws = wb.add_sheet('withdrawn_list')
                        ws.write(0, 1, school.name)
                        ws.write(1, 1, school.address)
                        ws.write(2, 2, ' Student  Withdrawn List for %s Session' %withdrawsession )
                        ws.write(3, 0, 'Name')
                        ws.write(3, 1, 'Admission No')
                        ws.write(3, 2, 'Class')
                        ws.write(3, 3, 'Arm')
                        ws.write(3, 4, 'Reason for Withdrawal')
                        ws.write(3, 5, 'Date Withdrawn')
                        k = 4
                        for jk in student_list :
                            ff = jk['klass']
                            #print ff
                            ws.write(k, 0, '%s' %ff)
                            k +=1
                            for jd in jk['student']:
                                ws.write(k, 0, jd.student)
                                ws.write(k, 1, jd.admissionno)
                                ws.write(k, 2, jd.klass)
                                ws.write(k, 3, jd.arm)
                                ws.write(k, 4, jd.reason)
                                ws.write(k, 5, jd.date_withdrawn.strftime("%d-%m-%Y"))
                                k += 1
                        wb.save(response)
                        return response
                    else:
                        return render(request,'student/withdrawn_report.html', {'form': form,'school':school,'students_list':student_list,'session':withdrawsession}, RequestContext(request))

            else:
                return render(request,'student/withdrawn_report.html', {
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode'],
                    'session':user['sessions']})
        else:
            return HttpResponseRedirect('/admissions/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')

def searchstudent(request,vid):
    if  "userid" in request.session:
      stuinfo = tblstudents.objects.get(id = vid)

      rec = stuinfo.tblStudentAcademicRecord_set.all()

      return render(request,'student/search.html',{'data':stuinfo})
    else:
        return HttpResponseRedirect('/login/')


def searchprofile(request):
    if  "userid" in request.session:
      user = request.session['userid']
      stuinfo = tblstudents.objects.get(fullname = user,admitted_session=currse)
      return render(request,'student/profile.html',{'data':stuinfo,'varuser':user})
    else:
        return HttpResponseRedirect('/login/')


def studentsuccessful(request):
    return render(request,'student/success.html', {})


def get_report(request, type='student'):
    '''gets a report on a given model defined by type. returns html, pdf or xls.
    type can be either student or withdrawn. if type is student the additional filter arg
    defines queryset filter to select. filter keys are klass, arm, dayboarding'''
    format = request.GET.get('format', 'html')
    school = get_object_or_404(School, pk=1)

    if type == 'student':
        filter = {'gone': False}

        if request.GET.get('class'):
            filter.update({'admitted_class': request.GET.get('class')})
        if request.GET.get('arm'):
            filter.update({'admitted_arm': request.GET.get('arm')})
        if request.GET.get('boarding'):
            filter.update({'dayboarding': True})

        queryset = tblstudents.objects.filter(**filter)
        title = 'List of Students'
        template = 'student/student_list.html'

    elif type == 'withdrawn':
        queryset = tblstudents.objects.filter(gone=True)
        title = 'List of Withdrawn Students'
        template = 'student/withdrawn_student_list.html'

    context = {'students_list': queryset, 'report_title': title, 'school': school}

    if format == 'html':
        return render(request,template, context)
    elif format == 'pdf':
        render_to_pdf(template, context)
    elif format == 'xls':
        render_to_xls(context)
    else: return Http404



# Wrapper to make a view handle both normal and api request
@csrf_exempt
def json_view(func):
    def wrap(req, *args, **kwargs):
        resp = func(req, *args, **kwargs)
        if isinstance(resp, HttpResponse):
            return resp
        return HttpResponse(json.dumps(resp), content_type="application/json")

    return wrap

@json_view
def autocomplete(request, gone=False):
    term = request.GET.get('term')

    qset = tblstudents.objects.filter(fullname__icontains=term, gone=gone)[:15]

    suggestions = []
    for i in qset:
        suggestions.append({'label': '%s %s %s' % (i.fullname, i.admitted_class, i.admitted_arm), 'value': i.pk})
    return suggestions

@json_view
def get_lga_as_list(request, state=None):
    lgas = LGA.objects.filter(state__iexact=state)
    lga_list = []

    for lga in lgas:
        lga_list.append(lga.lga)

    lga_list.sort()
    return lga_list

#************function for student search ****************
@csrf_exempt
def studentsearchajax(request):
    if  "userid" in request.session:

        varuser=request.session['userid']
        user = ratifyuser(varuser)
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                post = request.POST.copy()
                acccode = post['userid']
                if acccode=='':
                  return render(request,"namesearch.html")
                else:
                  data = tblstudents.objects.filter(branch=user['branch'], surname__contains = acccode)

                  return render(request,'student/sear.htm',{'data':data,'session':user['sessions']})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/sear.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

@csrf_exempt
def studentsearchajax1(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                post = request.POST.copy()
                acccode = post['userid']
                data = tblstudents.objects.filter(admitted_session = currse,admissionno__contains = acccode,gone = False)
                return render(request,'student/sear.htm',{'data':data,'session':currse})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/sear.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


