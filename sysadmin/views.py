
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import  Http404, HttpResponseRedirect, HttpResponse
from django.core.serializers.json import json


from schapp.utils import *
from platformowners.utils import *
from sysadmin.forms import *
from reportsheet.models import *
import datetime
from datetime import date,time,datetime
from reportsheet.utils import *
from num2words import num2words

# from student.models import Student
# from student.forms import *
# from django.core.serializers.json import json
# from django.contrib.sessions.models import Session




# from utilities.views import *

# from bill.models import *
# from bill.utils import getrandom

# from setup.models import *
# from bisect import bisect_left
# import os
# from assessment.getordinal import *
# from django.core.mail import send_mail
# from settings import MEDIA_ROOT as m_root



# import shutil
# from shutil import copy2
# import settings
# import random



def index(request):

    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user=tbluserprofile.objects.filter(email=email,password=password,status=1)
        if user.count() ==1:
            user=user.get()
            request.session['userid'] = user.email
            varuser = request.session['userid']
            return  HttpResponseRedirect('/welcome/')

        # else:
        #     cc = tblstudent.objects.filter(wallet=email,status=1,phone=password)
        #     if cc.count==1:
        #         cc=cc.get()
        #         request.session['userid'] = email
        #         varuser = request.session['userid']
        #         return  HttpResponseRedirect('/home/')

        varerr = "Invalid Login Credentials, Contact Administrator"
        return render(request,'login.html',{'varerr':varerr})

        # try:
        #     user=Student.objects.get(admissionno=username.upper(),surname=password, gone=False,admitted_session=currse)
        #     if user.admissionno==username.upper():
        #        request.session['userid'] = user.fullname
        #        return HttpResponseRedirect('/welcome/')
        # except:

        #     varerr = "Invalid Login Credentials, Contact Administrator"
        #     return render(request,'login.html',{'varerr':varerr})

    else:
        return render(request,'login.html')


def creatuser(request):
    if  "userid" in request.session:
        email = request.session['userid']
        user = ratifyuser(email)



        if user['admin']:

            if request.method == 'POST':

                email = request.POST['email']
                surname = request.POST['surname']
                firstname = request.POST['firstname']
                othername = request.POST['othername']
                phone = request.POST['phone']
                if 'photo' in request.FILES:
                    photo = request.POST['photo']
                else:
                    photo='staff_pix/user.png'


                staff_code=generate_code()

                sss = tblstaff.objects.filter(email=email,status=1) # if user is active anywhere

                if sss.count() == 0:
                    tblstaff(branch =user['branch'],email=email,surname= surname,
                    firstname= firstname, othername= othername,  phone=phone,
                    photo= photo, staff_code=staff_code, status= 1).save()


                staf = tblstaff.objects.get(email=email,status=1)

                uuu = tbluserprofile.objects.filter(email  = email, status =1)

                if uuu.count() == 0:
                    tbluserprofile(branch=user['branch'],platformownwer = 0,platformadmin = 0,
                     email = email, password = staff_code,staffrec= staf, status = 1).save()


                ppp = uuu.get(email=email)


                password= ppp.password
                company = f"{ppp.staffrec.surname} {ppp.staffrec.firstname} {ppp.staffrec.othername}"

                passwordlink(email,password,company)



                return HttpResponseRedirect('/controllers/createuser')

            else:

                return render(request,'sysadmin/createuser.htm',{
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})

        else:
            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')


def resetusermain(request):
    varerr =""
    if  "userid" in request.session:
        email = request.session['userid']
        user = ratifyuser(email)

        if user['admin']:

            if request.method == 'POST':

                form = resetuserform(request.POST) # A form bound to the POST data
                if form.is_valid():
                    email = form.cleaned_data['email']#

                    varvali = tbluserprofile.objects.filter(branch = user['branch'], email= email, status =1)
                    if varvali.count() == 1:
                        varvali=varvali.get()
                        varvali.password = "myschool"
                        varvali.save()
                        return HttpResponseRedirect('/controllers/resetuser/')


                    else:
                        return HttpResponseRedirect('/login/')


                return HttpResponseRedirect('/controllers/resetuser/')


            else:
                form = resetuserform()

            return render(request,'sysadmin/resetuser.htm',{'dashboard':user,'form':form})

        else:
            return HttpResponseRedirect('/login/')


    else:
        return HttpResponseRedirect('/login/')


def classteachermain(request):
    varerr =""
    if  "userid" in request.session:
        email = request.session['userid']

        user = ratifyuser(email)

        getdetails= tblclassteacher.objects.filter(branch=user['branch'], status = 1, session = user['sessions'])

        if user['admin']:
            if request.method == 'POST':

                email = request.POST['email']
                klass = request.POST['klass']
                arm = request.POST['arm']



                kls = tblbusinessstream.objects.filter(branch=user['branch'], stream_alias =klass)


                if kls.count() == 1:
                    kls=kls.get()

                    strr = tblbusinessstreamrooms.objects.filter( branch=user['branch'],stream= kls, room = arm)


                    if strr.count() == 1:
                        strr= strr.get()
                        stream_code=strr.streamrooms_code

                        staff = tblstaff.objects.filter(branch= user['branch'],email=email,status=1)

                        if staff.count() == 1:
                            staff= staff.get()
                            ttt = tblclassteacher.objects.filter(branch=user['branch'], room = strr, status = 1, session = user['sessions'])

                            if ttt.count() == 1:
                                varerr ="Class Already Taken By Teacher !"


                            elif ttt.count() == 0:
                                varerr= 'Class assigned successfully'

                                tblclassteacher(branch=user['branch'],room=strr,staffrec=staff,status=1,session=user['sessions']).save()
                        else:
                            varerr='email either Invalid or suspended'
                    else:
                        varerr= 'Invalid classroom'


                else:

                    varerr= 'Invalid stream'

            else:
                varerr=''

            return render(request,'sysadmin/teacher.htm',{'varuser':user['varuser'],'company':user['company'],
                'pincode':user['pincode'], 'getdetails':getdetails})

        else:
            return HttpResponseRedirect('/login/')


    else:
        return HttpResponseRedirect('/login/')




def admissionsofficer(request):
    varerr =""
    if  "userid" in request.session:
        email = request.session['userid']

        user = ratifyuser(email)

        getdetails= tbladmissionsofficer.objects.filter(branch=user['branch'], status = 1 )



        if user['admin']:
            if request.method == 'POST':

                email = request.POST['email']


                staff = tblstaff.objects.filter(branch= user['branch'],email=email,status=1)

                if staff.count() == 1:
                    staff= staff.get()

                    ttt = getdetails.filter(staff= staff)

                    if ttt.count() == 1:
                        varerr ="User Already assigned!"


                    elif ttt.count() == 0:
                        varerr= 'User assigned assigned successfully'

                        st = tbladmissionsofficer.objects.filter(branch=user['branch'], staff= staff)
                        if st.count() == 0:
                            varerr='Admissions officer created successfully'
                            admission_officer_code=generate_general_code()
                            tbladmissionsofficer(branch=user['branch'], staff= staff, admission_officer_code= admission_officer_code ,status =1).save()

                else:
                    varerr='email either Invalid or suspended'

            else:
                varerr=''

            return render(request,'sysadmin/admissionsofficer.html',{'varerr':varerr,'getdetails':getdetails, 'varuser':user['varuser'],
                    'company':user['company'],'pincode':user['pincode'] })

        else:
            return HttpResponseRedirect('/welcome/')

    else:
        return HttpResponseRedirect('/login/')

@csrf_exempt
def admisionso(request):
    if 'userid' in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method=='POST':
                varuser=request.session['userid']
                user=ratifyuser(varuser)

                post = request.POST.copy()
                acccode = post['userid']
                st = tbladmissionsofficer.objects.filter(branch=user['branch'], admission_officer_code=acccode)
                if st.count() ==1:
                    st=st.get()
                    selected='checked'
                    return render(request,'sysadmin/editadmisionofficer.html',{'myviews':st,'selected':selected})
                else:
                    msg='No records found'
                return render(request,'sysadmin/selectloan.html',{'msg':msg})
    else:
        return HttpResponseRedirect('/login/')


def deleteaddoff(request,vid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        seldata = tbladmissionsofficer.objects.get(admission_officer_code = vid)
        seldata.delete()
        return HttpResponseRedirect('/controllers/admissionsofficer/')

    else:
        return HttpResponseRedirect('/login/')



def setdl(request):
    if 'userid' in request.session:
        varuser=request.session['userid']

        user = ratifyuser(varuser)

        if user['admin']:
            return render(request,'sysadmin/deadlines.html',{'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})

        else:

            return HttpResponseRedirect('/welcome/')

    else:
        return HttpResponseRedirect('/login/')


def rsetr(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        user = ratifyuser(varuser)

        if user['admin']:


            varerr=''
            transdate=''
            access='Results'
            commence= 'Commencement'

            getdetails= tblresult.objects.filter(branch=user['branch']).order_by('deadline').reverse()



            if request.method=='POST':


                session=request.POST['session']
                term=request.POST['term']
                reportsheet=request.POST['reportsheet']
                dl=request.POST['deadline']

                yr,mn,dy = dl.split('-')
                yr=int(yr)
                mn=int(mn)
                dy=int(dy)

                if reportsheet != '---':

                    transdate = date(yr,mn,dy)
                    fff =tblresult.objects.filter(branch=user['branch'], session=session,reportsheet=reportsheet,term=term)
                    fdf = fff.count()
                    if fdf == 0:
                        tblresult(branch=user['branch'],session=session,term=term,reportsheet=reportsheet,deadline=transdate).save()
                    elif fdf == 1:
                        details= tblresult.objects.filter(branch=user['branch'],reportsheet=reportsheet,session=session,term=term).update(deadline=transdate)

                else:
                    varerr='Select reportsheet'

            return render(request,'sysadmin/setdeadline.html',{'varuser':user['varuser'],
                'company':user['company'],'varerr':varerr,
                'pincode':user['pincode'],'session':user['sessions'],'getdetails':getdetails,
                'access':access,'commence':commence,})

        else:
            return HttpResponseRedirect('/welcome/')


def header(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        vtoday = datetime.date.today()
        useracc = tbluserprofile.objects.get(email = email)
        schinfo = School.objects.get(id = 1)
        return render(request,'header.html',{'schinfo':schinfo,'useracc':useracc,'vvtoday':vtoday.strftime("%B %d,%Y")})
    else:
        return HttpResponseRedirect('/login/')


def backup(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        if request.method == 'POST':
            source = "C:/windows/www/schapp/sofis.db" #os.path.normpath(os.path.dirname(sofis.db))
            dest = "C:/Users/o'mato/Desktop/backup.db"
            shutil.copy2(source, dest)
            return render(request,'sysadmin/success1.html')
        else:
            return render(request,'sysadmin/backupdb.htm')
    else:
        return HttpResponseRedirect('/login/')


def setr(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        user=tbluserprofile.objects.get(username=varuser)
        uenter=user.createuser
        if uenter is False:
            return HttpResponseRedirect('/welcome/')
        return render(request,'sysadmin/deadlines.html',{'varuser':varuser})

    else:
        return HttpResponseRedirect('/login/')


def cfsetdl(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        user=tbluserprofile.objects.get(username=varuser)
        uenter=user.createuser
        varerr=''
        transdate=''
        getdetails= tblcf.objects.all().order_by('deadline').reverse()
        access= 'Course Form'
        commence= 'deadline'
        if uenter is False:
            return HttpResponseRedirect('/welcome/')
        if request.method=='POST':
            form = cfform(request.POST)
            if form.is_valid():
                session=form.cleaned_data['session']
                term=form.cleaned_data['term']
                dl=form.cleaned_data['date']
                caldate2 = dl.split('/')
                transdate = date(int(caldate2[2]),int(caldate2[0]),int(caldate2[1]))
                if tblcf.objects.filter(session=session,term=term).count()<1:
                    tblcf(session=session,term=term,deadline=transdate).save()
                else:
                    details= tblcf.objects.filter(session=session,term=term).update(deadline=transdate)
            else:
                varerr='Input date'

        else:
            form = cfform()
        return render(request,'sysadmin/setdeadline.html',{'form':form,'commence':commence,'varerr':varerr, 'varuser':varuser,'getdetails':getdetails,'access':access})

    else:
        return HttpResponseRedirect('/login/')




def autorun(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        user=ratifyuser(varuser)

        if user['admin']:
            varerr=''
            if request.method=='POST':
                reportsheet=request.POST['reportsheet']
                session=request.POST['sessions']
                term=request.POST['term']


                allstudent = tblStudentAcademicRecord.objects.filter(branch=user['branch'],admitted_session=session,
                    term=term,gone=False)


                coms=tblcom.objects.filter(branch=user['branch'])


                for stu in allstudent:
                    klass=stu.admitted_class
                    sss= getbusiness_section(user['branch'],klass)


                    if reportsheet == 'Mid Term': #SCORE SHEET':
                        for j in stu:
                            if StudentAcademicRecord.objects.filter(student=j,term=term).count()>0:
                                acade=StudentAcademicRecord.objects.get(student=j,term=term)
                                avr=int(acade.stu_ave1) * 5
                                mid=[]
                                for cat in coms:
                                    fb= cat.krang.split('-')[0]
                                    fb=int(fb)
                                    mid.append(fb)
                                mida=sorted(mid)
                                pos=0
                                pos=min(mida, key=lambda x:abs(x-float(avr)))
                                varerr='DONE WITH ZERO ERRORS'
                                coma=tblcom.objects.filter(krang__startswith=pos,category=category)
                                idvar=[]
                                for h in coma:
                                    idvar.append(h.id)
                                idvar=idvar
                                uid=0
                                uid = random.choice(idvar)
                                esther=tblcom.objects.get(id=uid)
                                StudentAcademicRecord.objects.filter(student=j,term=term).update(com2=esther.comment)


                    elif reportsheet=='End Term': #SUMMARY SHEET':
                        avr=stu.stu_ave_end  #compare this value with mean range

                        coma= coms.filter(subsection=sss['bsubsec'],startt__lte = avr, stopp__gte  = avr)


                        idvar=[]
                        for h in coma:
                            idvar.append(h.id)
                        idvar=idvar
                        uid=0
                        uid = random.choice(idvar)
                        esther=coma.get(id=uid)

                        varerr='DONE WITHOUT ERRORS'
                        stu.principal_comment_end  = esther.comment
                        stu.save()


                d = tblcomdone.objects.filter(branch =user['branch'],term = term, session=user['sessions'],reportsheet=reportsheet)
                if d.count()==0:
                    tblcomdone(branch =user['branch'],term = term, session=user['sessions'],reportsheet=reportsheet).save()
                else:
                    d.update(term=term)

                return render(request,'sysadmin/autorun.html',{'varuser':user['varuser'],
                        'company':user['company'],
                        'session':user['sessions'],
                        'varerr':varerr,
                        'pincode':user['pincode']})
            else:

                commi = tblcomdone.objects.filter(branch =user['branch'],session=user['sessions'])



            return render(request,'sysadmin/autorun.html',{'varuser':user['varuser'],
                    'company':user['company'],
                    'session':user['sessions'],
                    'comment':commi,
                    'pincode':user['pincode']})

        else:
            return HttpResponseRedirect('/welcome/')

    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def userviews(request):
    if 'userid' in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method=='POST':
                varuser=request.session['userid']
                post = request.POST.copy()
                acccode = post['userid']
                myviews=tbluserprofile.objects.filter(status='ACTIVE',username=varuser)
                return render(request,'welcome.html',{'myviews':myviews})
    else:
        return HttpResponseRedirect('/login/')

def comauto(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        user=ratifyuser(varuser)
        if user['admin']:
            autocom = tblcom.objects.filter(branch=user['branch']).order_by('startt')
            subsection=[]
            if request.method=='POST':

                psubsec=request.POST['subsection']
                rang=request.POST['range']
                comment=request.POST['comment']
                comment = str(comment).lower()

                # return render(request,'sysadmin/selectloan.html',{'msg':psubsec})


                p = tblplatformsubsections.objects.get(subsection=psubsec)

                bsubsection  =  tblbusinesssubsections.objects.get(branch= user['branch'],subsection=p)


                d,c=rang.split('-')
                com=tblcom(branch=user['branch'],subsection=bsubsection,startt=d,stopp=c,comment=comment).save()

                return HttpResponseRedirect('/controllers/comauto/')

            else:

                section = tblbusinesssubsections.objects.filter(branch=user['branch'])
                for k in section:
                    d=k.subsection.subsection
                    subsection.append(d)
                varerr=''

            return render(request,'sysadmin/auto.html',{'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode'],
                    'subsection':subsection})

        else:
            return HttpResponseRedirect('/welcome/')

    else:
        return render(request,'/login/')


@csrf_exempt
def ajaxrange(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                data = []
                kk = []

                p = tblplatformsubsections.objects.get(subsection=state)

                bsubsection  =  tblbusinesssubsections.objects.get(branch= user['branch'],subsection=p)


                dd =  tblcom.objects.filter(branch=user['branch'], subsection=bsubsection).order_by('startt')


                return render(request,'sysadmin/commm.html',{'autocom':dd})

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def popcomajax(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                data = []
                kk = []

                p = tblplatformsubsections.objects.get(subsection=state)


                bsubsection  =  tblbusinesssubsections.objects.get(branch= user['branch'],subsection=p)

                dd =  tblcognitivegrade.objects.filter(branch=user['branch'], subsection=bsubsection)

                for k in dd:
                    j=f"{k.start} - {k.end}"
                    kk.append(j)


                # return render(request,'sysadmin/selectloan.html',{'msg':state})

                return render(request,'sysadmin/compop.html',{'range':kk,'subsection':state})

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def codi(request):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/welcome/')
        varerr = ""
        getdetails =""
        if request.method == 'POST':
            form = cocoform(request.POST) # A form bound to the POST data
            if form.is_valid():
                teachername1 = form.cleaned_data['teachername']
                klass = form.cleaned_data['klass']
                teachername = str(teachername1).lower()
                if tblclassteacher.objects.filter(klass = klass,session = currse,teachername = 'N/A'):
                    varerr ="Class Already Taken By Teacher !"
                    getdetails = tblclassteacher.objects.filter(session = currse,teachername = 'N/A').order_by('klass')
                    return render(request,'sysadmin/codi.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))
                getsave = tblclassteacher(teachername = 'N/A',
                    klass = klass,
                    co_ordinator=teachername,
                    arm = 'N/A',
                    userid = varuser,
                    session = currse)
                getsave.save()
                return HttpResponseRedirect('/controllers/coco/')
        else:
            form = cocoform()
            getdetails = tblclassteacher.objects.filter(session = currse, teachername = 'N/A').order_by('klass')
        return render(request,'sysadmin/codi.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))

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


def subject_report(request):
    if "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False:
            return HttpResponseRedirect ('/sysadmin/access-denied/')
        varerr= ''
        getdetails = ''
        if request.method == 'POST':
            form = subject_report_form(request.POST)
            if form.is_valid():
                term = request.POST['term']
                subject = request.POST['subject']
                session = request.POST['session']
                klass = request.POST['klass']
                subclass = request.POST['subclass']
                stlist = SubjectScore.objects.filter(term = term, subject = subject, session = session, klass=klass).order_by('end_term_score').reverse()
                return render(request,'sysadmin/subject-report.htm',{'subject':subject, 'klass':klass,'session':session,'varerr':varerr,'form':form,'getdetails':stlist},context_instance = RequestContext(request))
            else:
                stlist=[]
                varerr = 'FORM NOT VALID'
                form = subject_report_form()
                return render(request,'sysadmin/subject-report.htm', {'form': form,'getdetails':stlist,'varerr':varerr},context_instance = RequestContext(request))
        else:
            stlist=[]
            form = subject_report_form()
            varerr = ''
            getdetails = '' #SubjectScore.objects.filter(session = session, term = term, klass = nclass, subject = subject).order_by('end_term_score')
        return render(request,'sysadmin/subject-report.htm', {'form': form,'getdetails':stlist,'varerr':varerr},context_instance = RequestContext(request))
    else:
        form = form = subject_report_form(request.POST)
        varerr =""
        return render(request,'login.html')


def subject_reports(request):
    if "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False:
            return HttpResponseRedirect ('/sysadmin/access-denied/')
        varerr= ''
        getdetails = ''
        if request.method == 'POST':
            form = subject_report_form(request.POST)
            if form.is_valid():
                #session = request.POST['session']
                term = request.POST['term']
                subject = request.POST['subject']
                session = request.POST['session']
                klass = request.POST['klass']
                subclass = request.POST['subclass']
                stlist=[]
                for j in Student.objects.filter(admitted_session=session, admitted_class = klass, gone = False):
                    if StudentAcademicRecord.objects.filter(student=j, session=session, term=term):
                        st = StudentAcademicRecord.objects.get(student = j,session = session,term = term)
                        if SubjectScore.objects.filter(academic_rec = st,klass = klass,subject = subject,session = session,term =term).order_by('end_term_score').reverse:
                            gs = SubjectScore.objects.get(academic_rec = st,klass = klass,subject = subject,session = session,term =term)
                            kk = {'house':gs.academic_rec.student.house,'admissionno':j.admissionno,'fullname':j.fullname,'klass':gs.klass,'arm':gs.arm,'sex':j.sex,'subject':gs.subject,'term':term,'end_term_score':gs.end_term_score}
                            stlist.append(kk)
                            stlist.sort()
                           # stlist.reverse()
                           # getdetails = SubjectScore.objects.filter(session = session, term = term, klass = klass, subject = subject).order_by('end_term_score').reverse
                return render(request,'sysadmin/subject-report.htm',{'varerr':varerr,'form':form,'getdetails':stlist})
            else:
                stlist=[]
                varerr = 'PLEASE ENTER SESSION'
                form = subject_report_form()
                return render(request,'sysadmin/subject-report.htm', {'form': form,'getdetails':stlist,'varerr':varerr},context_instance = RequestContext(request))
        else:
            stlist=[]
            form = subject_report_form()
            varerr = ''
            getdetails = '' #SubjectScore.objects.filter(session = session, term = term, klass = nclass, subject = subject).order_by('end_term_score')
        return render(request,'sysadmin/subject-report.htm', {'form': form,'getdetails':stlist,'varerr':varerr},context_instance = RequestContext(request))
    else:
        form = form = subject_report_form(request.POST)
        varerr =""
        return render(request,'login.html')




def logoutuser(request):
    try:
        del request.session['userid']
    except KeyError:
        pass
    return HttpResponseRedirect('/login/')

def changepassword(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr = ""
        if request.method == 'POST':
            form = changepassform(request.POST) # A form bound to the POST data
            if form.is_valid():
                oldpassword = form.cleaned_data['oldpassword']
                password = form.cleaned_data['password']
                password2 = form.cleaned_data['password2']
                if password == password2:
                    try:
                        user = tbluserprofile.objects.get(username = varuser,password=oldpassword)
                        #user = tbluseracc.objects.get(username = varuser)
                        user.password = password.lower()
                        user.save()
                        #********************************************
                        from ruffwal.rwadmin.models import tbluseracc
                        user = tbluseracc.objects.get(username = varuser,password=oldpassword)
                        user.password = password.lower()
                        user.save()
                        from hrm.rcwadmin.models import tbluseracc as rcad
                        user2 = rcad.objects.get(username = varuser,password=oldpassword)
                        user2.password = password.lower()
                        user2.save()
                        return HttpResponseRedirect('/logout/')
                    except:
                        varerr = "Invalid User"
                        return HttpResponseRedirect('/welcome/')
                else:
                    return HttpResponseRedirect('/welcome/')
            else:
                return HttpResponseRedirect('/welcome/')
        else:
            return HttpResponseRedirect('/welcome/')

    else:
        return HttpResponseRedirect('/login/')

def unatho(request):
    return render(request,'unautorise.htm',{})

@csrf_exempt
def getchangepassword(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                useracc = tbluserprofile.objects.get(email = email)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                #getdetails =  tbltemp.objects.get(id = acccode)
                form = changepassform()
                return render(request,'changepass.htm',{'varuser':varuser,'varerr':varerr,'form':form,'user':useracc.username,'pass':useracc.password})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def change_password(request):
    if  "userid" in request.session:
            # form = changepassform()
            varuser = request.session['userid']
            useracc = tbluserprofile.objects.get(email = email)
            if request.method == 'POST':
                post = request.POST.copy()
                acccode = post['userid']
                #getdetails =  tbltemp.objects.get(id = acccode)
                form = changepassform()
                return render(request,'changepass.htm',{'varuser':varuser,'form':form,'user':useracc.username})
            else:
                return render(request,'changepass.htm',{'varuser':varuser,'user':useracc.username,'pass':useracc.password})
    else:
        return HttpResponseRedirect('/login/')

# def newuser(request):
#     if  "userid" in request.session:
#         varuser = request.session['userid']
#         user = tbluserprofile.objects.get(email = email)
#         uenter = user.createuser
#         if uenter is False :
#             return HttpResponseRedirect('/welcome/')
#         varerr = ""
#         getdetails =''
#         # if request.method == 'POST':
#         #     form = creatuserform(request.POST) # A form bound to the POST data
#         #     if form.is_valid():
#         username = request.post['username']
#         staffname = request.POST['staffname']
#                 tday = date.today()
#                 if tbluserprofile.objects.filter(username = username):
#                     varerr = "User In Existence !"
#                     getdetails = tbluserprofile.objects.all().order_by('staffname')
#                     return render(request,'sysadmin/createuser.htm',{'varerr':varerr,'form':form,'getdetails':getdetails})
#                 user = tbluserprofile(username = username.lower(),password='myschool',staffname =  staffname.lower(),expires = tday,status ='ACTIVE',userid = varuser,created = date.today())
#                 user.save()
#                 try:
#                        #********************************************
#                         from ruffwal.rwadmin.models import tbluseracc
#                         user = tbluseracc(username = username.lower(),password='myschool',staffname =  staffname.lower(),expiredate = tday,status ='ACTIVE',userid = varuser)
#                         user.save()
#                         from hrm.rcwadmin.models import tbluseracc as rcad
#                         user2 = rcad(username = username.lower(),password='myschool',staffname =  staffname.lower(),expiredate = tday,status ='ACTIVE',userid = varuser)
#                         user2.save()
#                         return HttpResponseRedirect('/controllers/createuser')
#                 except:
#                         varerr = "This User Can Not be Created"
#                         return HttpResponseRedirect('/controllers/createuser')
#         else:
#             form = creatuserform()
#             getdetails = tbluserprofile.objects.filter(status='ACTIVE').order_by('staffname')
#         return render(request,'sysadmin/createuser.htm',{'varerr':varerr,'form':form,'getdetails':getdetails})
#     else:
#         return HttpResponseRedirect('/login/')



def creatuserp(request):
    k = ['SS 1', 'SS 2', 'SS 3']
    for k in k:
        rec = StudentAcademicRecord.objects.filter(klass=k,session='2021/2022',term ='First')
        for rec in rec:
            ag_sc=SubjectScore.objects.filter(subject='AGRICULTURAL SCIENCE', academic_rec=rec,term='First',session='2021/2022').delete()






@csrf_exempt
def usersearchajax(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                post = request.POST.copy()
                acccode = post['userid']
                if acccode=='':
                  return render(request,"namesearch.html")
                else:
                  data = tbluserprofile.objects.filter(status = 'ACTIVE', staffname__contains = acccode)
                  return render(request,'sysadmin/user_ajax.html',{'getdetails':data,'session':acccode})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/sear.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def usersearchajax1(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':

                varuser=request.session['userid']
                user = ratifyuser(varuser)


                post = request.POST.copy()
                acccode = post['userid']
                if acccode=='':
                  return render(request,"namesearch.html")
                else:
                  data = tbluserprofile.objects.filter(branch=user['branch'],status = acccode)
                  return render(request,'sysadmin/user_ajax.html',{'getdetails':data})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'student/sear.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

def dashboard(request):
    if "userid" in request.session:
        return render(request,'dashboard.html')
    else:
        HttpResponseRedirect('/login/')

@csrf_exempt
def getuseraccountmain(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = tbluserprofile.objects.get(id = acccode)
                return render(request,'sysadmin/edituser.htm',{'varuser':varuser,'varerr':varerr,'getdetails':getdetails},context_instance = RequestContext(request))
            else:
                gdata = ""
                return render(request,'rsetup/index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'rsetup/getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

def editusermain(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
           return HttpResponseRedirect('/welcome/')
        varerr =""
        getdetails =""
        if request.method == 'POST':
            username = request.POST["username"]
            staffname = request.POST["staffname"]
            status = request.POST["status"]
            uname = str(staffname)
            uname = uname.lower()
            uuname = uname.replace(' ','-')
            #********************************************
            #****************************************************
            getdetails = tbluserprofile.objects.get(id = ind)
            getdetails.staffname = uuname
            getdetails.status = status
            getdetails.userid = varuser
            getdetails.save()
            try:

                from ruffwal.rwadmin.models import tbluseracc
                getdetails = tbluseracc.objects.get(id = ind)
                getdetails.staffname = uuname
                getdetails.status = status
                getdetails.userid = varuser
                getdetails.save()

                from hrm.rcwadmin.models import tbluseracc as rcad
                getdetails = rcad.objects.get(id = ind)
                getdetails.staffname = uuname
                getdetails.status = status
                getdetails.userid = varuser
                getdetails.save()

                return HttpResponseRedirect('/controllers/createuser/')

            except:
                return HttpResponseRedirect('/controllers/createuser/')
        else:
            return HttpResponseRedirect('/controllers/createuser/')

        #return render(request,'sysadmin/edituser.htm',{'varuser':varuser,'varerr':varerr,'getdetails':getdetails},context_instance = RequestContext(request))

    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getstudentacademic(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = tbluserprofile.objects.get(id = acccode)
                if getdetails.setup is True:
                    setup = 'checked'
                else:
                    setup = 'unchecked'

                if getdetails.studentregistration is True:
                    studentregistration = 'checked'
                else:
                    studentregistration = 'unchecked'

                if getdetails.editregistration is True:
                    editregistration = 'checked'
                else:
                    editregistration = 'unchecked'

                if getdetails.studentreport is True:
                    studentreport = 'checked'
                else:
                    studentreport = 'unchecked'

                if getdetails.withdraw is True:
                    withdraw = 'checked'
                else:
                    withdraw = 'unchecked'

                if getdetails.returngonestudent is True:
                    returngonestudent = 'checked'
                else:
                    returngonestudent = 'unchecked'

                if getdetails.withdrawnreport is True:
                    withdrawnreport = 'checked'
                else:
                    withdrawnreport = 'unchecked'

                if getdetails.expensedecription is True:
                    expensedecription = 'checked'
                else:
                    expensedecription = 'unchecked'

                if getdetails.billsetup is True:
                    billsetup = 'checked'
                else:
                    billsetup = 'unchecked'

                if getdetails.additionalexpenses is True:
                    additionalexpenses = 'checked'
                else:
                    additionalexpenses = 'unchecked'

                if getdetails.printbill is True:
                    printbill = 'checked'
                else:
                    printbill = 'unchecked'

                if getdetails.billschedule is True:
                    billschedule = 'checked'
                else:
                    billschedule = 'unchecked'

                if getdetails.reportsheet is True:
                    reportsheet = 'checked'
                else:
                    reportsheet = 'unchecked'

                if getdetails.broadsheet is True:
                    broadsheet = 'checked'
                else:
                    broadsheet = 'unchecked'
                return render(request,'sysadmin/edituseraca.htm',{'varuser':varuser,'varerr':varerr,'getdetails':getdetails,'setup':setup,'studentregistration':studentregistration,'editregistration':editregistration,'studentreport':studentreport,'withdraw':withdraw,'returngonestudent':returngonestudent,'withdrawnreport':withdrawnreport,'expensedecription':expensedecription,'billsetup':billsetup,'additionalexpenses':additionalexpenses,'printbill':printbill,'billschedule':billschedule,'reportsheet':reportsheet,'broadsheet':broadsheet},context_instance = RequestContext(request))
            else:
                gdata = ""
                return render(request,'rsetup/index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'rsetup/getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')





def edituseraca(request,vid):
    setup = False
    studentregistration = False
    editregistration=  False
    studentreport = False
    withdraw = False
    returngonestudent = False
    withdrawnreport = False
    expensedecription = False
    billsetup = False
    additionalexpenses = False
    printbill = False
    billschedule = False
    reportsheet = False
    broadsheet = False
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
          return HttpResponseRedirect('/welcome/')
        varerr =""
        getdetails =""
        if request.method == 'POST':
            #********************************************
            #****************************************************
            if "setup" in request.POST:
                setup = True
            if "studentregistration" in request.POST:
                studentregistration = True
            if "editregistration" in request.POST:
                editregistration = True
            if "studentreport" in request.POST:
                studentreport = True
            #***************************************************
            if "withdraw" in request.POST:
                withdraw = True
            if "returngonestudent" in request.POST:
                returngonestudent = True
            if "withdrawnreport" in request.POST:
                withdrawnreport = True
            if "expensedecription" in request.POST:
                expensedecription = True
            if "billsetup" in request.POST:
                billsetup = True
                #************************
            if "additionalexpenses" in request.POST:
                additionalexpenses = True
            if "printbill" in request.POST:
                printbill = True
            if "billschedule" in request.POST:
                billschedule = True
            if "reportsheet" in request.POST:
                reportsheet = True
            if "broadsheet" in request.POST:
                broadsheet = True
            try:
                getdetails = tbluserprofile.objects.get(id = ind)
                getdetails.setup = setup
                getdetails.studentregistration = studentregistration
                getdetails.editregistration = editregistration
                getdetails.studentreport = studentreport
                getdetails.withdraw = withdraw
                getdetails.returngonestudent = returngonestudent
                getdetails.withdrawnreport = withdrawnreport
                getdetails.expensedecription = expensedecription
                getdetails.billsetup =  billsetup
                getdetails.additionalexpenses = additionalexpenses
                getdetails.printbill = printbill
                getdetails.billschedule = billschedule
                getdetails.reportsheet =  reportsheet
                getdetails.broadsheet = broadsheet
                getdetails.userid = varuser
                getdetails.save()
                return HttpResponseRedirect('/controllers/createuser/')

            except:
                return HttpResponseRedirect('/controllers/createuser/')

                #*****************************
        else:

            return HttpResponseRedirect('/controllers/createuser/')
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getadmin(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = tbluserprofile.objects.get(id = acccode)
                if getdetails.createuser is True:
                    createuser = 'checked'
                else:
                    createuser = 'unchecked'
                return render(request,'sysadmin/edituseradmin.htm',{'varuser':varuser,'varerr':varerr,'getdetails':getdetails,'createuser':createuser},context_instance = RequestContext(request))
            else:
                gdata = ""
                return render(request,'rsetup/index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'rsetup/getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def homeview(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails =tbluserprofile.objects.get(id = acccode, status='ACTIVE')
                if getdetails.configuration is True:
                    configuration = 'checked'
                else:
                    configuration = 'unchecked'

                if getdetails.enrollment is True:
                    enrollment='checked'
                else:
                    enrollment = 'unchecked'

                if getdetails.reportsheet is True:
                    reportsheet = 'checked'
                else:
                    reportsheet = 'unchecked'

                if getdetails.curriculum is True:
                    curriculum = 'checked'
                else:
                    curriculum = 'unchecked'

                if getdetails.billing is True:
                    billing = 'checked'
                else:
                    billing = 'unchecked'

                if getdetails.accounts is True:
                    accounts = 'checked'
                else:
                    accounts = 'unchecked'

                if getdetails.staffaffairs is True:
                    staffaffairs = 'checked'
                else:
                    staffaffairs = 'unchecked'

                if getdetails.controllers is True:
                    controllers = 'checked'
                else:
                    controllers = 'unchecked'
                return render(request,'sysadmin/edithome.html',{'configuration':configuration,
                    'varuser':varuser,
                    'varerr':varerr,
                    'enrollment':enrollment,
                    'reportsheet':reportsheet,
                    'curriculum':curriculum,
                    'billing':billing,
                    'accounts':accounts,
                    'staffaffairs':staffaffairs,
                    'controllers':controllers,
                    'getdetails':getdetails},context_instance = RequestContext(request))
            else:
                gdata = ""
                return render(request,'rsetup/index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'rsetup/getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def editmyhome(request,vid):
    configuration = 0
    enrollment=  0
    reportsheet = 0
    curriculum = 0
    billing = 0
    staffaffairs = 0
    accounts = 0
    controllers = 0
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
          return HttpResponseRedirect('/welcome/')
        varerr =""
        getdetails =""
        if request.method == 'POST':
            #********************************************
            #****************************************************
            if "configuration" in request.POST:
                configuration = True
            if "enrollment" in request.POST:
                enrollment = True
            if "reportsheet" in request.POST:
                reportsheet = True
            #***************************************************
            if "curriculum" in request.POST:
                curriculum = True
            if "billing" in request.POST:
                billing = True
            if "accounts" in request.POST:
                accounts = True
            if "staffaffairs" in request.POST:
                staffaffairs = True

            if "controllers" in request.POST:
                controllers = True
                #************************

            getdetails = tbluserprofile.objects.get(id = ind)
            getdetails.configuration=configuration
            getdetails.enrollment=enrollment
            getdetails.reportsheet=reportsheet
            getdetails.curriculum=curriculum
            getdetails.billing=billing
            getdetails.accounts=accounts
            getdetails.staffaffairs=staffaffairs
            getdetails.controllers=controllers
            getdetails.save()
            return HttpResponseRedirect('/controllers/createuser/')

        else:

            return HttpResponseRedirect('/controllers/createuser/')
    else:
        return HttpResponseRedirect('/login/')


def edituseradmin(request,vid):
    createuser = False
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
           return HttpResponseRedirect('/welcome/')
        varerr =""
        getdetails =""
        if request.method == 'POST':
            #********************************************
            #****************************************************
            if "createuser" in request.POST:
                createuser = True
            try:
                getdetails = tbluserprofile.objects.get(id = ind)
                getdetails.createuser = createuser
                getdetails.userid = varuser
                getdetails.save()
                return HttpResponseRedirect('/controllers/createuser/')

            except:
                return HttpResponseRedirect('/controllers/createuser/')

                #*****************************
        else:

            return HttpResponseRedirect('/controllers/createuser/')
    else:
        return HttpResponseRedirect('/login/')


def adminunautomain(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        return render(request,'sysadmin/unautorise.htm',{'varuser':varuser,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')








def subjectgroupmain(request):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/welcome/')
        varerr = ""
        getdetails =""
        if request.method == 'POST':
            form = grpteacher(request.POST) # A form bound to the POST data
            if form.is_valid():
                teachername1 = form.cleaned_data['teachername']
                klass = form.cleaned_data['klass']
                grp = form.cleaned_data['grp']
                subject = form.cleaned_data['subject']
                teachername = str(teachername1).lower()
                if groupteacher.objects.filter(klass = klass,group=grp,session = currse,subject = subject,teachername = teachername):
                    varerr ="CANT'T ASSIGN USER TO TWO GROUPS OF SAME SUBJECT !"
                    getdetails = groupteacher.objects.filter(session = currse).order_by('klass','group')
                    return render(request,'sysadmin/subjectgroup.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))
                if groupteacher.objects.filter(klass = klass,session = currse,subject = subject,teachername = teachername):
                    varerr ="Subject Already Taken By Teacher !"
                    getdetails = groupteacher.objects.filter(session = currse).order_by('klass','group')
                    return render(request,'sysadmin/subjectgroup.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))


                if tblsubjectteacher.objects.filter(teachername=varuser,klass=klass,subject=subject,session=currse).count()>0 :
                    varerr = 'set up not possible'
                    return HttpResponseRedirect('/controllers/subject_group/')
                else:
                    getsave = groupteacher(teachername = teachername,klass = klass,group = grp,subject = subject,creator = varuser,session = currse,status = "ACTIVE")
                    getsave.save()
                return HttpResponseRedirect('/controllers/subject_group/')

            else:
                varerr ="Invalid User Name"
                getdetails = groupteacher.objects.filter(session = currse).order_by('klass','group')
                return render(request,'sysadmin/subjectgroup.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails})
        else:

            form = grpteacher()
            varerr='Enter username'
            getdetails = groupteacher.objects.filter(session = currse).order_by('klass','group')
        return render(request,'sysadmin/subjectgroup.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails})

    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getclassteacher(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = tblclassteacher.objects.get(id = acccode)
                return render(request,'sysadmin/editclassteacher.htm',{'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def daterr(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = tblterm.objects.get(id = acccode)
                form=dateform(request.POST)
                return render(request,'sysadmin/deldate.html',{'form':form,'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def durations(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = tblterm.objects.get(branch=user['branch'],id = acccode)


                return render(request,'sysadmin/dura.html',{'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

def deleteduration(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)
        varerr =""
        if request.method=='POST':
            duration=int(request.POST['duration'])
            term = tblterm.objects.get(id = vid)
            term=term.term
            seldata = tblterm.objects.filter(id = vid).update(duration=duration)

            k = tblStudentAcademicRecord.objects.filter(branch=user['branch'],admitted_session=user['sessions'],term=term)
            k.update(days_open=duration)

            for d in k:
                d.days_present = duration - d.days_absent
                d.save()


        return HttpResponseRedirect('/controllers/term-status/')

    else:
        return HttpResponseRedirect('/login/')

@csrf_exempt
def getautocom(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = tblcom.objects.get(id = acccode)
                return render(request,'sysadmin/esitcomment.htm',{'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

def editautocomment(request,vid):
    if 'userid' in request.session:
        if request.method=='POST':
            comment=request.POST['comment']
            tb=tblcom.objects.get(id=vid)

            # cate=tb.category
            # rang=tb.krang
            # tb=tblcom.objects.filter(category=cate).order_by('category')
            # r=0
            # for j in tb:
            #     if j.comment==comment:
            #         r=1
            #         varerr='A similar Comment already exist for this category'
            #     else:
            #         r=0
            # if r==0:

            co=tblcom.objects.filter(id=vid).update(comment=comment)
        return HttpResponseRedirect('/controllers/comauto/')

    else:
        return HttpResponseRedirect('/login/')




@csrf_exempt
def getcodi(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = tblclassteacher.objects.get(id = acccode)
                return render(request,'sysadmin/editcodi.htm',{'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



def deleteclassteacher(request,vid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        seldata = tblclassteacher.objects.get(id = vid)
        seldata.delete()
        return HttpResponseRedirect('/controllers/classteacher/')

    else:
        return HttpResponseRedirect('/login/')


def deletedate(request,vid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)
        varerr =""
        if request.method=='POST':
            duration=request.POST['mydate']
            term = tblterm.objects.get(id = vid)
            term=term.term
            seldata = tblterm.objects.filter(branch=user['branch'],id = vid).update(start_date=duration)


            tblStudentAcademicRecord.objects.filter(branch=user['branch'], admitted_session=user['sessions'],term=term).update(next_term_start=duration)


        return HttpResponseRedirect('/controllers/term-status/')

    else:
        return HttpResponseRedirect('/login/')





def deletecoco(request,vid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        seldata = tblclassteacher.objects.get(id = vid)
        seldata.delete()
        return HttpResponseRedirect('/controllers/coco/')

    else:
        return HttpResponseRedirect('/login/')



def subjectteachermainf(request):
    varerr =""
    if  "userid" in request.session:
        term = ['First','Second', 'Third']
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/welcome/')
        varerr = ""
        getdetails =""
        if request.method == 'POST':
            form = sussss(request.POST) # A form bound to the POST data
            if form.is_valid():
                teachername1 = form.cleaned_data['teachername']
                klass = form.cleaned_data['klass']
                subject = form.cleaned_data['subject']
                rooms = form.cleaned_data['room']
                teachername = str(teachername1).lower()

                tttt= tbluserprofile.objects.filter(username=teachername)
                ttc=tttt.count()

                even_i=[]

                for i in range(0, len(rooms)):
                    if i % 2 ==0:
                        even_i.append(str(rooms[i]))

                # erw=[str(rooms[i]) for i in range (0,len(rooms)) if i % 2 == 0]

                if ttc == 1 :

                    try:

                        if groupteacher.objects.get(teachername=varuser, klass=klass,session=currse,subject=subject):
                            return HttpResponseRedirect('/controllers/subjectteacher/')


                    except:
                        arm = rooms.upper()

                        # for kkk in even_i:
                        #     kkk=kkk.lower()
                        #     if kkk == 's':
                        #         arm='Science'
                        #     elif kkk == 'ar':
                        #         arm = 'Art'
                        #     elif kkk == 'co':
                        #         arm = 'Commercial'
                        #     else:
                        #         arm = kkk.upper()


                        for trm in term:
                            if tblsubjectteacher.objects.filter(teachername=teachername, klass=klass,arm=arm,subject=subject,term=trm,session=currse).count()==0:

                                tblsubjectteacher(teachername = teachername,klass = klass,arm = arm,
                                    subject = subject,term = trm,
                                    creator = varuser,session = currse,status = "ACTIVE").save()


                        return HttpResponseRedirect('/controllers/subjectteacher/')


                    tbluserprofile.objects.filter(username=teachername).update(reportsheet=1)

                else:

                    return HttpResponseRedirect('/controllers/subjectteacher/')
        else:

            form = sussss()
            # varerr='wrong set up'
            getdetails = tblsubjectteacher.objects.filter(session = currse).order_by('teachername','klass','arm','term')
        return render(request,'sysadmin/subjectteacher.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))

    else:
        return HttpResponseRedirect('/login/')




def subjectteachermain(request):
    varerr =""
    if  "userid" in request.session:
        email = request.session['userid']

        user = ratifyuser(email)

        getdetails= tblsubjectteacher.objects.filter(branch=user['branch'], status = 1, session = user['sessions'])

        if user['admin']:
            if request.method == 'POST':

                email = request.POST['email']
                klass = request.POST['klass']
                arm = request.POST['arm']
                subject= request.POST['subject']


                term =  ['First','Second', 'Third']



                kls = tblbusinessstream.objects.filter(branch=user['branch'], stream_alias =klass)


                if kls.count() == 1:
                    kls=kls.get()

                    strr = tblbusinessstreamrooms.objects.filter( branch=user['branch'],stream= kls, room = arm)


                    if strr.count() == 1:
                        strr= strr.get()
                        stream_code=strr.streamrooms_code

                        staff = tblstaff.objects.filter(branch= user['branch'],email=email,status=1)


                        if staff.count() == 1:
                            staff= staff.get()

                            for term in term:

                                ttt = tblsubjectteacher.objects.filter(branch=user['branch'], term=term, subject=subject, room = strr, status = 1, session = user['sessions'])

                                if ttt.count() == 1:
                                    ttt=ttt.get()
                                    varerr =f"Subject already assigned to {ttt.staffrec.surname}  {ttt.staffrec.firstname} {ttt.staffrec.othername}"

                                elif ttt.count() == 0:
                                    varerr= 'Subject assigned successfully'

                                    tblsubjectteacher(branch=user['branch'],room=strr,stream=kls, staffrec=staff,subject=subject,term=term, status=1,session=user['sessions']).save()

                        else:
                            varerr='email either Invalid or suspended'
                    else:
                        varerr= 'Invalid classroom'


                else:

                    varerr= 'Invalid stream'



            else:
                varerr=''

            return render(request,'sysadmin/subjectteacher.htm',
                {'varuser':user['varuser'],
                'company':user['company'],
                'varerr':varerr,
                'pincode':user['pincode'],
                'getdetails':getdetails})

        else:
            return HttpResponseRedirect('/welcome/')
    else:
        return HttpResponseRedirect('/login/')







@csrf_exempt
def subrepajax(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                email = request.session['userid']
                user=ratifyuser(email)
                varerr =""
                post = request.POST.copy()
                accode = post['userid']
                state = accode
                kk = []


                df = tblplatformsubjectdept.objects.get(dept = state)


                psec = df.section.section
                psec = tblplatformsections.objects.get(section=psec)


                psubsec = df.subsection.subsection
                psubsec= tblplatformsubsections.objects.get(subsection=psubsec)

                bsec= tblbusinesssections.objects.get(branch=user['branch'],  section=  psec, status = 1 )
                bsubsec = tblbusinesssubsections.objects.get(branch=user['branch'], section=bsec, subsection= psubsec)



                bs = tblbusinesssubjectdept.objects.get(branch=user['branch'], department = df, section= bsec, subsection=  bsubsec)





                subject = tblbusinesssubject.objects.filter(branch=user['branch'], section=bsec, subsection = bsubsec,department=bs)



                if subject.count() > 0:
                    for j in subject:
                        kk.append(j.subject)
                else:
                    kk.append('NIL')
                return HttpResponse(json.dumps(kk), content_type ='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')





# Wrapper to make a view handle both normal and api request
def json_view(func):
    def wrap(req, *args, **kwargs):
        resp = func(req, *args, **kwargs)
        if isinstance(resp, HttpResponse):
            return resp
        return HttpResponse(json.dumps(resp), content_type="application/json")

    return wrap

@json_view
def autocomplete(request):
    varuser = request.session['userid']

    user = ratifyuser(varuser)

    term = request.GET.get('term')
    gset = tbluserprofile.objects.filter(branch=user['branch'], email__contains = term)[:10]
    suggestions = []
    for i in gset:
        suggestions.append({'label': '%s :: %s' % (i.staffrec.surname,i.staffrec.firstname), 'email': i.email})
    return suggestions

@json_view
def autocompletes(request):
    term = request.GET.get('term')
    gset = tbluserprofile.objects.filter(username__contains = term)[:10]
    suggestions = []
    for i in gset:
        suggestions.append({'label': '%s :: %s' % (i.username,i.staffname), 'username': i.staffname})
    return suggestions



@csrf_exempt
def getsubjectteacher(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = tblsubjectteacher.objects.get(id = acccode)
                return render(request,'sysadmin/editsubjectteacher.htm',{'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getgrpteacher(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = groupteacher.objects.get(id = acccode)
                return render(request,'sysadmin/editgrpteacher.htm',{'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

def deletesubjectteacher(request,vid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        seldata = tblsubjectteacher.objects.get(id = vid)
        seldata.delete()
        return HttpResponseRedirect('/controllers/subjectteacher/')

    else:
        return HttpResponseRedirect('/login/')

def deletegrpteacher(request,vid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        seldata = groupteacher.objects.get(id = vid)
        seldata.delete()
        return HttpResponseRedirect('/controllers/subject_group/')

    else:
        return HttpResponseRedirect('/login/')


def principalmain(request):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/welcome/')
        varerr = ""
        getdetails =""
        if request.method == 'POST':
            form = principalform(request.POST) # A form bound to the POST data
            if form.is_valid():
                teachername1 = form.cleaned_data['teachername']
                teachername = str(teachername1).lower()
                if teachername == "":
                    varerr ="Invalid User Name"
                    getdetails = Principal.objects.filter(session = currse).order_by('teachername')
                    return render(request,'sysadmin/principal.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))
                if Principal.objects.filter(session = currse,teachername = teachername):
                    varerr ="Teacher in Existence !"
                    getdetails = Principal.objects.filter(session = currse).order_by('teachername')
                    return render(request,'sysadmin/principal.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))
                getsave = Principal(teachername = teachername,userid = varuser,session = currse)
                getsave.save()
                return HttpResponseRedirect('/controllers/principal/')
        else:
            form = principalform()
            getdetails = Principal.objects.filter(session = currse).order_by('teachername')
        return render(request,'sysadmin/principal.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))

    else:
        return HttpResponseRedirect('/login/')



def population(request):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)


        if user['admin']:


            if request.method=='POST':

                session = request.POST['session']
                term = request.POST['term']

                dddt1 = datetime.now()
                dddt = dddt1.date()


                klass = tblStudentAcademicRecord.objects.filter(branch=user['branch'],term=term,admitted_session=session,gone=0)
                ss = tblstudents.objects.filter(branch=user['branch'])

                kkk = [a.admitted_class for a in klass]
                unique_list = list(set(kkk))

                unique_list.sort()



                tty=[]
                total=0
                for k in unique_list:

                    if term == 'First':
                        sd = klass.filter(admitted_class=k,  first_term=1)


                    elif term == 'Second':
                        sd = klass.filter(admitted_class=k, second_term=1)

                    else:
                        sd = klass.filter(admitted_class=k, third_term=1)

                    count= sd.count()


                    gh={'klass':k, 'total':count}
                    tty.append(gh)
                    total=total+ count

                    if user['branch'].id == 19:
                        amount= total * 1000
                    else:
                        amount= total * 1500


                    fig = num2words(int(amount))


                return render(request,'sysadmin/stupop.html',

                    {'company':user['company'],
                    'varuser':user['varuser'],'total':total,
                    'amount':amount,
                    'getdetails':tty,
                    'term':term,
                    'session':session,
                    'datte':dddt,
                    'words':fig})


                    # {'varuser':,

                    #                      'session':user['sessions'],
                    #                     'pincode':user['pincode']})




            return render(request,'sysadmin/population.html',{'varuser':user['varuser'],
                    'company':user['company'],
                     'session':user['sessions'],
                    'pincode':user['pincode']})


                # {'varuser':varuser,'form':form,'school':schinfo},context_instance = RequestContext(request))
        else:
            return HttpResponseRedirect('/welcome/')


    else:
        return HttpResponseRedirect('/login/')



def getschoolpop(request):
    if  "userid" in request.session:
        if request.is_ajax():
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,term = acccode.split(':')


                klass = Class.objects.filter()

                tty=[]
                total=0
                for k in klass:


                    if term == 'First':
                        sd = Student.objects.filter(admitted_session=currse,gone=0, first_term=1,admitted_class=k)
                        count= sd.count()

                        gh={'klass':k, 'total':count}
                        tty.append(gh)
                        total=total+ count

                    elif term == 'Second':
                        sd = Student.objects.filter(admitted_session=currse,gone=0, second_term=1,admitted_class=k)
                        count= sd.count()

                        gh={'klass':k, 'total':count}
                        tty.append(gh)

                        total=total+ count


                    else:
                        sd = Student.objects.filter(admitted_session=currse,gone=0, third_term=1,admitted_class=k)
                        count= sd.count()

                        total=total+ count

                        gh={'klass':k, 'total':count}
                        tty.append(gh)


                return render_to_response('sysadmin/stupop.html',{'total':total,'getdetails':tty,'term':term,'session':session})


            else:
                gdata = ""
                return render_to_response('index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render_to_response('getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')





@csrf_exempt
def getprin(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = Principal.objects.get(id = acccode)
                return render(request,'sysadmin/editprincipal.htm',{'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

def deleteprincipal(request,vid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        seldata = Principal.objects.get(id = vid)
        seldata.delete()
        return HttpResponseRedirect('/controllers/principal/')

    else:
        return HttpResponseRedirect('/login/')

def expire(request,vid):
    varerr =""
    vardate = datetime.date.today()
    vardate1 = vardate.strftime('%B %d,%Y')
    if request.method == 'POST':
        form = unlockform(request.POST) # A form bound to the POST data
        if form.is_valid():
            pin = form.cleaned_data['pin']
            if tblpin.objects.filter(ydate__year = year):
                gdate = tblpin.objects.get(ydate__year = year)
                gpin = gdate.pin
                k = encrypt(str(pin))
                if gpin == k:
                    l = encrypt1(str(pin))
                    gdate.used = l
                    gdate.save()
                    return HttpResponseRedirect('/login/')
                else:
                    varerr = "Invalid PIN"
                    return render(request,'sysadmin/expire.htm',{'form':form,'varerr':varerr,'vardate1':vardate1,'year':year})
            else:
                varerr = "Invalid YEAR/PIN"
                return render(request,'sysadmin/expire.htm',{'form':form,'varerr':varerr,'vardate1':vardate1,'year':year})

        else:
            varerr = "Invalid PIN"
            return render(request,'sysadmin/expire.htm',{'form':form,'varerr':varerr,'vardate1':vardate1,'year':year})
    else:
        form = unlockform()
        return render(request,'sysadmin/expire.htm',{'varerr':varerr,'vardate1':vardate,'form':form,'year':year})

def paybill(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/welcome/')
        varerr =""
        getdetails =""
        if request.method == 'POST':
            form = paybillform(request.POST) # A form bound to the POST data
            if form.is_valid():
                year = form.cleaned_data['year']
                tday = date(int(year),1,1)
                if tblpin.objects.filter(ydate__year = tday.year):
                    gdate = tblpin.objects.get(ydate__year = tday.year)
                    gpin = gdate.pin
                    gused = gdate.used
                    k = decrypt1(str(gused))
                    uu = encrypt(k)
                    if str(gpin) == str(uu):
                        varerr = "Year Already Paid For,Thank You"
                        return render(request,'sysadmin/paybill.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))
                    else:
                        try:
                            del request.session['userid']
                        except KeyError:
                            pass
                        return HttpResponseRedirect('/controllers/page-expire/%s/'%int(tday.year))
                else:
                    try:
                        del request.session['userid']
                    except KeyError:
                        pass
                    return HttpResponseRedirect('/controllers/page-expire/%s/'%int(tday.year))
            else:
                varerr = "Invalid Year"
                return render(request,'sysadmin/paybill.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))
        else:
            form = paybillform()
            return render(request,'sysadmin/paybill.htm',{'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},context_instance = RequestContext(request))
    else:
        return HttpResponseRedirect('/login/')


#Here We Enable And Disable Term
def termenable(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)

        if user['admin']:


            term1=['First','Third']
            term2=['Second','Third']
            term3=['First','Second']

            varerr = ""
            getdetails =""
            if request.method == 'POST':
                term = request.POST['term']
                status = request.POST['status']
                if term == 'First':
                    if status =='True':
                        tblterm.objects.filter(branch=user['branch'], term=term).update(status= 1)
                        for t in term2:
                            tblterm.objects.filter(term=t).update(status=0)



                elif term == 'Second':
                    if status=='True':
                        tblterm.objects.filter(term=term).update(status=1)
                        for t in term1:
                            tblterm.objects.filter(term=t).update(status=0)
                elif term=='Third':
                    if status=='True':
                        tblterm.objects.filter(term=term).update(status= 1 )
                        for t in term3:
                            tblterm.objects.filter(term=t).update(status=0 )

                # sst = Student.objects.filter(admitted_session=currse)
                return HttpResponseRedirect('/controllers/term-status/')
            else:
                form = 0

                # teacherenableform()
                getdetails = tblterm.objects.filter(branch=user['branch'])

            return render(request,'sysadmin/enableterm.htm',

                    {'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode'],'getdetails':getdetails})




                # 'varuser':varuser,'varerr':varerr,'form':form,'getdetails':getdetails},
                # context_instance = RequestContext(request)


        else:
            return HttpResponseRedirect('/welcome/')

    else:
        return HttpResponseRedirect('/login/')



def dataentry(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)

        if user['admin']:

            if request.method=='POST':
                if "dataentry" in request.POST:
                    dataentry=True
                    done='data entry turned on successfully'
                else:
                    dataentry=False
                    done='data entry turned off successfully'

                entry = tblde.objects.get(branch=user['branch'])
                entry.status=dataentry
                entry.save()



            getdetails = tblde.objects.get(branch=user['branch']).status
            if getdetails==1:
                getdetails='checked'
                done='data entry is currently turned on'
            else:
                done='data entry is currently turned off'



            return render(request,'sysadmin/dataentry.html',{'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode'],'checked':getdetails,'done':done})


        else:
            return HttpResponseRedirect('/welcome/')

    else:
        return HttpResponseRedirect('/login/')



def excemptions(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/welcome/')

        getdetails = tblde.objects.all()
        return render(request,'sysadmin/exempt.html',{'varuser':varuser,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')


def reportable(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)

        if user['admin']:

            getdetails =""
            if request.method == 'POST':
                report = request.POST['report']
                status = request.POST['status']
                myreport=tblreportsheet.objects.get(branch=  user['branch'], reportsheet=report)
                myreport.status=status
                myreport.save()


                if report == 'Mid term':
                    if myreport.status == 'True':
                        tblreportsheet.objects.filter(branch=user['branch'],reportsheet='End term').update(status=False)
                    else:
                        tblreportsheet.objects.filter(branch=  user['branch'],reportsheet='End term').update(status= True)

                elif report == 'End term':
                    if status == 'True':
                        tblreportsheet.objects.filter(branch=  user['branch'],reportsheet='Mid term').update(status= False)
                    else:
                        tblreportsheet.objects.filter(branch=  user['branch'],reportsheet='Mid term').update(status= True)


                # msg=f"report is {report} status is {myreport.status}"

                # return render(request,'sysadmin/selectloan.html',{'msg':msg})

                return HttpResponseRedirect('/controllers/reportsheet/')
            else:
                getdetails = tblreportsheet.objects.filter(branch=user['branch'])
        else:
            return HttpResponseRedirect('/welcome/')


        return render(request,'sysadmin/enablereport.html',
            {'varuser':user['varuser'],
            'company':user['company'],
            'pincode':user['pincode'],'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')


#*****************************search for student *************************************
def search_student(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        return render(request,'studentsearch.htm',{'varuser':varuser},context_instance = RequestContext(request))
    else:
        return HttpResponseRedirect('/login/')


#**************Promoting the student ****************************************
def student_promotion(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/welcome/')
        varerr = ""
        succ =""
        if request.method == 'POST':
            succ =""
            form = promotion_form(request.POST)
            if form.is_valid():
                oldclass = request.POST['oldclass']
                newclass = request.POST['newclass']
                session = request.POST['session']
                subclass = request.POST['subclass']
                if oldclass > newclass:
                    succ ="Demotion not possible!!"
                    return render(request,'sysadmin/promotion.htm',{'form': form,'succ':succ})

                if oldclass == newclass:
                    succ ="Current class Same as new class!!"
                    return render(request,'sysadmin/promotion.htm',{'form': form,'succ':succ})

                if subclass == '---':
                    succ ="PLEASE SELECT APPRPRIATE SUBJECT CATEGORY"
                    return render(request,'sysadmin/promotion.htm',{'form': form,'succ':succ})


                if Student.objects.filter(admitted_session = session, admitted_class = oldclass,gone = False).count()==0:
                    succ ="NO STUDENTS TO PROMOTE!!"
                    return render(request,'sysadmin/promotion.htm',{'form': form,'succ':succ})

                x,y = str(session).split('/')
                k = int(x) + 1
                n = int(y) + 1
                newsession = str(k)+'/'+str(n)

                sj = Subject.objects.filter(category = subclass).count()
                sj = sj+1

                terrm = ['First', 'Second', 'Third']

                pk5 = Student.objects.filter(admitted_session = session,
                    admitted_class = oldclass,
                    gone = False).order_by('admissionno')

                for p in pk5 :
                    ll = str(p.studentpicture).split('/')[1]
                    n,e = str(ll).split('.')
                    stpic = str(n)+'.'+str(e).lower()
                    sp = os.path.join(m_root, 'studentpix/%s'%stpic)

                    if os.path.exists(sp) is True:
                        pics = 'studentpix/'+stpic  #p.studentpicture
                    else:
                        pics = 'studentpix/user.png'


                    submit = Student(third_term = True,
                        second_term=True,
                        first_term = True,
                        birth_date= p.birth_date,
                        admitted_session = newsession,
                        firstname = p.firstname,
                        surname = p.surname,
                        othername = p.othername,
                        address = p.address,
                        sex = p.sex,
                        birth_place = p.birth_place,
                        state_of_origin =p.state_of_origin,
                        lga = p.lga,
                        fathername =p.fathername,
                        fatheraddress = p.fatheraddress,
                        fathernumber = p.fathernumber,
                        fatheroccupation =p.fatheroccupation,
                        fatheremail = p.fatheremail,
                        prev_school =p.prev_school,
                        prev_class = p.prev_class,
                        admitted_class = newclass,

                        admitted_arm = subclass.upper(),
                        subclass = subclass,

                        admissionno = p.admissionno,
                        house = p.house,
                        dayboarding = p.dayboarding,

                        userid = p.userid,
                        studentpicture = p.studentpicture).save()


    ############# treating affective, psychomotive and subjectscore####################


                    for term in terrm:
                        StudentAcademicRecord(student=p,
                            klass= newclass,
                            arm= subclass.upper(),
                            term=term,
                            session=newsession).save()

                        st = StudentAcademicRecord.objects.get(student=p,
                                term=term,
                                session=newsession)

                        AffectiveSkill(academic_rec=st).save()
                        PsychomotorSkill(academic_rec=st).save()


###############ADDING COMPUSORY SUBJECTS***************************************A
                        for n in range (1,sj):
                            sub = Subject.objects.get(category = subclass, num = n)

                            if sub.category2 == 'Compulsory':
                                tr =SubjectScore(academic_rec = st,
                                    subject = sub.subject,
                                    num = n, klass = newclass,
                                    session = newsession,
                                    arm = subclass.upper(),
                                    term = term).save()

#**********************88 treating accounts****************************
                succ = "Successful !!!"
                return render(request,'sysadmin/promotion.htm',{'form': form,'succ':succ})
        else:
            form = promotion_form()
        return render(request,'sysadmin/promotion.htm', {'form': form,'succ':succ})
    else:
        return HttpResponseRedirect('/login/')


#**************Updating The School Calendar ****************************************

def calendar_update(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)# tbluserprofile.objects.get(email = email)

        if user['admin']:
            varerr = ""
            succ =""
            if request.method == 'POST':
                succ =""
                form = calendar_form(request.POST)
                if form.is_valid():
                    oldsession = request.POST['session']
                    sessionnew = request.POST['sessionnew']


                    currentsession.objects.all().update(session =sessionnew)
                    aalstu = Student.objects.filter(admitted_session=oldsession,gone=0)

                    for kk in aalstu:

                        old_class = kk.admitted_class

                        if old_class =='JS 1':
                            newclass='JS 2'

                        elif old_class== 'JS 2':
                            newclass= 'JS 3'

                        elif old_class== 'SS 1':
                            newclass= 'SS 2'

                        elif old_class== 'SS 2':
                            newclass= 'SS 3'


                        subclass=kk.subclass
                        arm = kk.admitted_arm



                        if  old_class=='JS 3' or old_class=='SS 3':
                            sub=0

                        else:
                            try:
                                Student.objects.get(admissionno=kk.admissionno,
                                    admitted_session=sessionnew)
                            except:

                                Student(birth_date= kk.birth_date,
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
                                    admitted_class = newclass,
                                    admitted_arm = arm,
                                    admissionno = kk.admissionno,
                                    house = kk.house,
                                    dayboarding = kk.dayboarding,
                                    subclass = subclass,
                                    userid = varuser,
                                    # studentpicture = 'studentpix/user.png'
                                    studentpicture = kk.studentpicture).save() #takenote



                    newstu = Student.objects.filter(admitted_session=sessionnew,gone=0)

                    for akrec in newstu:

                        terrm = ['First', 'Second', 'Third']
                        for term in terrm:

                            StudentAcademicRecord(student=akrec,
                                klass= akrec.admitted_class,
                                arm= akrec.admitted_arm,
                                term=term,
                                session=sessionnew).save()

                            co = StudentAcademicRecord.objects.get(student=akrec, term = term)

                            AffectiveSkill(academic_rec=co).save()
                            PsychomotorSkill(academic_rec=co).save()

                           #counts no of subjects
                            P = Subject.objects.filter(category = akrec.subclass).count()
                            P = P+1
                            for n in range (1,P):
                                sub = Subject.objects.get(category = akrec.subclass, num = n)
                                if sub.category2 == 'Compulsory':

                                    SubjectScore(academic_rec = co,
                                        subject = sub.subject,
                                        num = n,
                                        klass = akrec.admitted_class,
                                        session = sessionnew,
                                        arm = akrec.admitted_arm,
                                        term = term).save()

                lk = tblterm.objects.filter().update(session=sessionnew,duration=0,start_date='2022-09-05')
                tblsubjectteacher.objects.filter().update(session=sessionnew)
                tblclassteacher.objects.filter().update(session=sessionnew)
                tblresult.objects.all().delete()
                tblcf.objects.all().delete()
                Session.objects.all().delete()

                tblsubjectteacher.objects.all().delete()
                tblclassteacher.objects.all().delete()

                # Migrationhistory.objects.all().delete()

                succ = "Successful !!!"
                return render(request,'sysadmin/updatecalendar.htm',{'form': form,'succ':succ})
            else:
                k=0
                # form = calendar_form()
            return render(request,'sysadmin/updatecalendar.htm'
                # , {'form': form,'succ':succ}
                )
        else:
            return HttpResponseRedirect('/welcome/')
    else:
        return HttpResponseRedirect('/login/')


#for demo password *************************************************************
def passwordrequest(request):
    varerr = ""
    varerr2 = ""
    form = useraccform()
    vtoday = date.today()
    vvtoday = vtoday.year
    schinfo = School.objects.get(id = 1)
    if request.method == 'POST':
        form2 = userloginform(request.POST) # A form bound to the POST data
        if form2.is_valid():
            emailm = str(form2.cleaned_data['email']).lower()
            try:
                body ='Thank you for your interest in our school management software (SchApp) \n\n username : testuser \n\n password : 12345 \n\n\n Ruffwal Support Team \n +2348033204305,+2348062916005'
                body2 ="%s requested for user account for SchApp."%emailm
                send_mail('Demo Password For School Management Software',body, 'support@ruffwal.com',[emailm],fail_silently=False)
                send_mail('Demo Password For School Management Software',body2, 'support@ruffwal.com',['info@ruffwal.com'],fail_silently=False)
                varerr2 = "Check your email for your login details"
                return render(request,'login.html',{'varerr2':varerr2,'form':form,'form2':form2,'schinfo':schinfo,'vvtoday':vvtoday},context_instance = RequestContext(request))
            except :
                varerr2 = "Error occurred, Please Check your connection"
                return render(request,'login.html',{'varerr2':varerr2,'form':form,'form2':form2,'schinfo':schinfo,'vvtoday':vvtoday},context_instance = RequestContext(request))
        else:
            varerr2 = "Invalid E-mail !!!"
            return render(request,'login.html',{'varerr2':varerr2,'form':form,'form2':form2,'schinfo':schinfo,'vvtoday':vvtoday},context_instance = RequestContext(request))
    else:
        form = useraccform()
        form2 = userloginform()
        return render(request,'login.html',{'form':form,'form2':form2,'varerr':varerr,'schinfo':schinfo,'vvtoday':vvtoday})

#****************  Upload for the school website ***************************************
def online_result(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/welcome/')
        varerr = ""
        succ =""
        if request.method == 'POST':
            succ =""
            form = online_result_form(request.POST)
            if form.is_valid():
                term = request.POST['term']
                newclass = request.POST['newclass']
                klass = newclass
                session = request.POST['session']
                if klass.startswith('J'):
                    k= Subject.objects.filter(category='JS').order_by('num')
                elif klass.startswith('Y'):
                     k= Subject.objects.filter(category='Year').order_by('num')
                else:
                   k= Subject.objects.all().exclude(category='Year').exclude(category='JS').order_by('num')
                subjdic = {}
                for sub in k:
                   jk = {sub.subject:sub.subject}
                   subjdic.update(jk)
                sublist = subjdic.keys()
                #print 'List of subjects',sublist
                stulist = []
                for p in Student.objects.filter(admitted_session = session,admitted_class = klass,gone = False):
                    acaderec = StudentAcademicRecord.objects.get(student = p,session = session,term = term)
                    affskill = AffectiveSkill.objects.get(academic_rec = acaderec)
                    psycho = PsychomotorSkill.objects.get(academic_rec = acaderec)
                    #*********treating subjects ********************************
                    getdic = {}
                    for js in sublist:
                        if SubjectScore.objects.filter(academic_rec = acaderec,klass = klass,session = session,subject = js).count() == 0:
                           u = {js:{'ca1':0,'ca2':0,'exam':0,'termscore':0,'subavg':0,'grade':'Nil','remark':'Nil','teacher':'Nil'}}
                        else:
                           totsubject = SubjectScore.objects.get(academic_rec = acaderec,klass = klass,session = session,subject = js)
                           if term == "Third":
                              subavg = totsubject.annual_avg
                           else:
                               subavg = totsubject.end_term_score
                           u = {js:{'ca1':totsubject.first_ca,'ca2':totsubject.second_ca,'exam':totsubject.exam_score,'termscore':totsubject.end_term_score,'subavg':subavg,'grade':totsubject.grade,'remark':totsubject.remark,'teacher':totsubject.subject_teacher}}
                        getdic.update(u)

                    #*********************************************************
                    subject = SubjectScore.objects.filter(academic_rec = acaderec,term = term)
                    di = {'student':p,'academic':acaderec,'affective':affskill,'psyco':psycho,'subject':getdic}
                    stulist.append(di)
                response = HttpResponse(content_type="application/ms-excel")
                titl = str(klass).replace(' ','') + '_'+str(term)
                response['Content-Disposition'] = 'attachment; filename=%s.xls'%titl
                wb = xlwt.Workbook()
                ws = wb.add_sheet('%s'%titl)
                v = 11
                ws.write(0,0,'Surname')
                ws.write(0,1,'Sex')
                ws.write(0,2,'Class')
                ws.write(0,3,'Session')
                ws.write(0,4,'Arm')
                ws.write(0,5,'Time School Open')
                ws.write(0,6,'Admission Number')
                ws.write(0,7,'No of Time Present')
                ws.write(0,8,'House')
                ws.write(0,9,'Next Term Begin')
                ws.write(0,10,'Term')
                for p in sublist:
                    ws.write(0, v, "ca1_"+str(p))
                    v += 1
                    ws.write(0, v, "ca2_"+str(p))
                    v += 1
                    ws.write(0, v, "exam_"+str(p))
                    v += 1
                    #ws.write(0, v, "end_term_score_"+str(p))
                    #v += 1
                    #ws.write(0, v, "subavg_"+str(p))
                    #v += 1
                    ws.write(0, v, "grade_"+str(p))
                    v += 1
                    ws.write(0, v, "remark_"+str(p))
                    v += 1
                    ws.write(0, v, "teacher_"+str(p))
                    v += 1
                ws.write(0, v, 'punctuality')
                v += 1
                ws.write(0, v, 'neatness')
                v += 1
                ws.write(0, v, 'honesty')
                v += 1
                ws.write(0, v, 'initiative')
                v += 1
                ws.write(0, v, 'self_control')
                v += 1
                ws.write(0, v, 'reliability')
                v += 1
                ws.write(0, v, 'perseverance')
                v += 1
                ws.write(0, v, 'politeness')
                v += 1
                ws.write(0, v, 'attentiveness')
                v += 1
                #ws.write(0, v, 'rel_with_people')
                #v += 1
                ws.write(0, v, 'cooperation')
                v += 1
                ws.write(0, v, 'organizational_ability')
                v += 1

                ws.write(0, v, 'handwriting')
                v += 1
                ws.write(0, v, 'games')
                v += 1
                ws.write(0, v, 'art')
                v += 1
                #ws.write(0, v, 'painting')
                #v += 1
                ws.write(0, v, 'music')
                v += 1
                ws.write(0, v, 'Class Teacher Remark')
                v += 1
                ws.write(0, v, 'Principal Remark')
                v += 1

                k = 1
                for jd in stulist:
                    c = 11
                    ws.write(k, 0, jd['student'].fullname)
                    ws.write(k, 1, jd['student'].sex)
                    ws.write(k, 2, jd['student'].admitted_class)
                    ws.write(k, 3, jd['student'].admitted_session)
                    ws.write(k, 4, jd['student'].admitted_arm)
                    ws.write(k, 5, jd['academic'].days_open)
                    ws.write(k, 6, jd['student'].admissionno)
                    ws.write(k, 7, jd['academic'].days_present)
                    ws.write(k, 8, jd['student'].house)
                    ws.write(k, 9, str(jd['academic'].next_term_start))
                    ws.write(k, 10, jd['academic'].term)
                    for q in sublist:
                        ws.write(k, c, jd['subject'][q]['ca1'])#.strftime("%d-%m-%Y")
                        c += 1
                        ws.write(k, c, jd['subject'][q]['ca2'])
                        c += 1
                        ws.write(k, c, jd['subject'][q]['exam'])
                        c += 1
                        #ws.write(k, c, jd['subject'][q]['termscore'])
                        #c += 1
                        #ws.write(k, c, jd['subject'][q]['subavg'])
                        #c += 1
                        ws.write(k, c, jd['subject'][q]['grade'])
                        c += 1
                        ws.write(k, c, jd['subject'][q]['remark'])
                        c += 1
                        ws.write(k, c, jd['subject'][q]['teacher'])
                        c += 1
                    ws.write(k, c, jd['affective'].punctuality)
                    c += 1
                    ws.write(k, c, jd['affective'].neatness)
                    c += 1
                    ws.write(k, c, jd['affective'].honesty)
                    c += 1
                    ws.write(k, c, jd['affective'].initiative)
                    c += 1
                    ws.write(k, c, jd['affective'].self_control)
                    c += 1
                    ws.write(k, c, jd['affective'].reliability)
                    c += 1
                    ws.write(k, c, jd['affective'].perseverance)
                    c += 1
                    ws.write(k, c, jd['affective'].politeness)
                    c += 1
                    ws.write(k, c, jd['affective'].attentiveness)
                    c += 1
                    #ws.write(k, c, jd['affective'].rel_with_people)
                    #c += 1
                    ws.write(k, c, jd['affective'].cooperation)
                    c += 1
                    ws.write(k, c, jd['affective'].organizational_ability)
                    c += 1

                    ws.write(k, c, jd['psyco'].handwriting)
                    c += 1
                    ws.write(k, c, jd['psyco'].games)
                    c += 1
                    ws.write(k, c, jd['psyco'].art)
                    c += 1
                    #ws.write(k, c, jd['psyco'].painting)
                    #c += 1
                    ws.write(k, c, jd['psyco'].music)
                    c += 1

                    ws.write(k, c, jd['academic'].class_teacher_comment)
                    c += 1
                    ws.write(k, c, jd['academic'].principal_comment)
                    c += 1

                    k += 1
                wb.save(response)
                return response
                succ = "Successful !!!"
                return render(request,'sysadmin/onlineresult.htm',{'form': form,'succ':succ})
        else:
            form = online_result_form()
        return render(request,'sysadmin/onlineresult.htm', {'form': form,'succ':succ})
    else:
        return HttpResponseRedirect('/login/')
#****************************Online Statement of account *************************
def online_statement(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = email)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/welcome/')
        varerr = ""
        succ =""
        if request.method == 'POST':
            succ =""
            form = statement_form(request.POST)
            if form.is_valid():
                session = request.POST['session']
                year = str(session).split('/')[1]
                varstart = date(int(year),1,1)
                varend = date(int(year),12,31)
                sublist = []
                for p in Student.objects.filter(admitted_session = session):
                    admno = p.admissionno
                    if tblaccount.objects.filter(acccode = admno):
                       acc = tblaccount.objects.get(acccode = admno)
                       accno = admno
                       getdata = tbltransaction.objects.filter(acccode = accno,transdate__range=(varstart,varend)).order_by('transdate','id')
                       bal = 0
                       dd ={}
                       getdetails =""
                       opbal = getopbal(accno,varstart,acc.groupname)
                       bal = opbal
                       ref = ""
                       dbal = ""
                       for jd in getdata:
                          groupname = jd.groupname
                          debit =jd.debit
                          credit = jd.credit
                          particulars = jd.particulars
                          refno =jd.refno
                          transdate = jd.transdate
                          accname =  jd.accname
                          acccode =  jd.acccode
                          transid = jd.transid
                          bal = bal + debit - credit
                          ref = ref +"tran date ="+ str(transdate.day)+"/"+str(transdate.month)+"/"+str(transdate.year)+"~"+"Particulars ="+str(particulars)+"~"+"references ="+str(refno)+"~"+"debit ="+str(debit)+"~"+"credit ="+str(credit)+"|"
                          dbal = dbal + str(bal)+"|"
                       j = {'name':str(p.surname).title() +' ' + str(p.firstname).title(),'accno':accno,'admno':admno,'lastdate':str(acc.lasttrandate.day)+"/"+str(acc.lasttrandate.month)+"/"+str(acc.lasttrandate.year),'openbal':opbal,'ref':ref,'balance':dbal}
                       sublist.append(j)
                    else:
                        pass
                response = HttpResponse(content_type="application/ms-excel")
                titl = "statement"
                response['Content-Disposition'] = 'attachment; filename=%s.xls'%titl
                wb = xlwt.Workbook()
                ws = wb.add_sheet('%s'%titl)
                v = 1
                #ws.write(0,0,'Surname')
                ws.write(0,1,'Name')
                ws.write(0,2,'Account No')
                ws.write(0,3,'Admission No')
                ws.write(0,4,'Last Transaction Date')
                ws.write(0,5,'Opening Balance')
                ws.write(0,6,'transdate_particulars_references/chq/transfer_debit_credit')
                #ws.write(0,7,'Balance')
                for p in sublist:
                    ws.write(v, 1, p['name'])
                    ws.write(v, 2, p['accno'])
                    ws.write(v, 3, p['admno'])
                    ws.write(v, 4, p['lastdate'])
                    ws.write(v, 5, p['openbal'])
                    ws.write(v, 6, p['ref'])
                    #ws.write(v, 7, p['balance'])
                    v += 1
                wb.save(response)
                return response
                succ = "Successful !!!"
                return render(request,'sysadmin/onlinestatement.htm',{'form': form,'succ':succ})
        else:
            form = statement_form()
        return render(request,'sysadmin/onlinestatement.htm', {'form': form,'succ':succ})
    else:
        return HttpResponseRedirect('/login/')


