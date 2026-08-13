# Create your views here.
from django.core.serializers.json import json
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse, HttpResponseRedirect, Http404
from django.shortcuts import redirect, render, get_object_or_404







from platformowners.utils import *
from reportsheet.utils import *
from academics.utils import *

from student.models import *
from sysadmin.models import *
from reportsheet.models import *
from django.db.models import Max,Sum


import datetime

# from reportsheet.forms import *
# from setup.models import *
# from bill.utils import *
# from assessment.getordinal import *
# from assessment.utils import *
# from assessment.bsheet import *
# from lesson.models import *
# from utilities.views import *

# from assignment.models import *
# from datetime import date

# import locale
# locale.setlocale(locale.LC_ALL,'')
# import xlwt
# import decimal



def wel(request):

    if  "userid" in request.session:
        varuser=request.session['userid']
        user = ratifyuser(varuser)
        return render(request,'reportsheet/success_cl.html',{
            'varuser':user['varuser'],
            'company':user['company'],
            'pincode':user['pincode']})
    else:
        return HttpResponseRedirect('/login/')



def studentreportll(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)
        if user['classteacher']:

            varerr =''


            if request.method == 'POST':

                session= request.POST['sessions']
                klass= request.POST['klass']
                arm = request.POST['arm']
                dayboarding = request.POST['dayboarding']

                disclass =''
                disarm = ''

                term= current_term()
                if dayboarding=='All':

                    student=tblStudentAcademicRecord.objects.filter(branch= user['branch'],
                        admitted_session = session,
                        term = term,
                        admitted_class =klass,
                        admitted_arm =arm,
                        gone = False)

                    return render(request,'reportsheet/student_list3.html', {'varuser':user['varuser'],'students_list':student,
                        'session':user['sessions'], 'disclass':disclass,'disarm':disarm,'company':user['company']})


                else:

                    student=tblStudentAcademicRecord.objects.filter(branch= user['branch'],
                        admitted_session = session,
                        term = term,
                        admitted_class =klass,
                        admitted_arm =arm,
                        dayboarding = dayboarding,gone = False)


                disclass = klass
                disarm = arm


                if 'filtermethod' in request.POST:
                    # filtermethod = request.POST['filtermethod']

                    response = HttpResponse(content_type="application/ms-excel")
                    response['Content-Disposition'] = 'attachment; filename=studentlist.xls'
                    wb = xlwt.Workbook()
                    ws = wb.add_sheet('studentlist')
                    ws.write(0, 4, school.name)
                    ws.write(1, 4, school.address)
                    ws.write(2, 2, '%s %s :: Student List for %s Session' %(disclass,disarm, session) )
                    ws.write(3, 0, 'Name')
                    ws.write(3, 1, 'Sex')
                    ws.write(3, 2, 'Admission No')
                    ws.write(3, 3, 'Class')
                    ws.write(3, 4, 'Arm')
                    ws.write(3, 5, 'House')
                    ws.write(3, 6, 'Day/Boarding')
                    ws.write(3, 7, 'Phone Number')
                    ws.write(3, 8, 'E-Mail')
                    k = 4
                    for jd in student:
                       ws.write(k, 0, jd.fullname)
                       ws.write(k, 1, jd.sex)
                       ws.write(k, 2, jd.admissionno)
                       ws.write(k, 3, jd.admitted_class)
                       ws.write(k, 4, jd.admitted_arm)
                       ws.write(k, 5, jd.house)
                       ws.write(k, 6, jd.dayboarding)
                       ws.write(k, 7, jd.fathernumber)
                       ws.write(k, 8, jd.fatheremail)
                       k += 1
                    wb.save(response)
                    return response
                else:
                    return render(request,'reportsheet/student_list2.html', {'varuser':user['varuser'],'students_list':student,
                        'session':user['sessions'], 'disclass':disclass,'disarm':disarm,'company':user['company']})

            else:

                return render(request,'reportsheet/student_list.html', { 'varuser':user['varuser'],'company':user['company'],
                    'session':user['sessions'], 'varerr':varerr})

        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')

    else:
        return HttpResponseRedirect('/login/')

def commentcadddd(request):
    if  "userid" in request.session:
        varuser=request.session['userid']
        user=ratifyuser(varuser)
        if user['classteacher']:
            varerr=''
            return render(request,'reportsheet/entcom.html',{
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'session':user['sessions'],
                    'varerr':varerr})

        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')


    else:
        return HttpResponseRedirect('/login/')



def enterca(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)

        if user['subteacher']:
            if request.method == 'POST':
                session = request.POST['sessions']
                klass = request.POST['klass']
                term = request.POST['term']
                arm = request.POST['arm']
                subject = request.POST['subject']
                reporttype = request.POST['reporttype']

                pp = tblrunp.objects.get(branch=user['branch'] , session = user['sessions'],
                    klass=klass,  term=term,arm=arm,reportsheet=reporttype)


                return HttpResponseRedirect('/reportsheet/secondary_print_assessment/' + pp.tblrunp_code + "/")


            else:
                return render(request,'reportsheet/enterca_cl.html',{
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'session':user['sessions'],
                    'pincode':user['pincode']})

        return HttpResponseRedirect('/reportsheet/access-denied/')

    else:
        return HttpResponseRedirect('/login/')

#*****************************************Printing Secondary School Teacher Report**************************

def secondary_teacher_report(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)
        stlist=[]
        stlist_end=[]


        pp = tblrunp.objects.get(tblrunp_code=vid)
        rep=pp.reportsheet
        session=pp.session
        klass= pp.klass
        arm = pp.arm
        term = pp.term



        bstream = tblbusinessstream.objects.get(branch=user['branch'],stream_alias = pp.klass)

        room= tblbusinessstreamrooms.objects.get(branch= user['branch'],
            stream=bstream,room = pp.arm)


        ccc = tblclassteacher.objects.filter(branch= user['branch'],room =room, session = pp.session)


        ddd  = tblStudentAcademicRecord.objects.filter(branch=user['branch'],
            admitted_session = user['sessions'],
            term = pp.term,
            admitted_class = pp.klass,
            admitted_arm = pp.arm,gone=False)




        student =student
        akrec = tblStudentAcademicRecord.objects.filter(branch=user['branch'],student=student,admitted_session=user['sessions'],
            term=term,admitted_class=klass,arm=arm)



        subscore =  tblsubjectScores.objects.filter(branch=user['branch'], academic_rec = akrec,classroom=room)


        try:
            Arm.objects.get(arm=arm)
            for j in Student.objects.filter(admitted_session = session,
                admitted_class = klass,
                admitted_arm = arm,
                gone = False).order_by('fullname'):


                if StudentAcademicRecord.objects.filter(student = j,session = session,term = term):
                    st = StudentAcademicRecord.objects.get(student = j,session = session,term = term)
                    if SubjectScore.objects.filter(academic_rec = st,klass = klass,subject = subject,session = session,arm=arm,term =term):

                        gs = SubjectScore.objects.get(academic_rec = st,
                            klass = klass,
                            subject = subject,
                            session = session,
                            arm=arm,
                            term =term)

                        kk = {'id':gs.id,
                        'arm':j.admitted_arm,
                        'klass':j.admitted_class,
                        'admissionno':j.admissionno,
                        'fullname':j.fullname,
                        'subject':gs.subject,
                        'term':str(term),
                        'first_ca':gs.first_ca,
                        'second_ca':gs.second_ca,
                        'third_ca':gs.third_ca,
                        'unified_test':gs.fifth_ca,
                        'mid_term':gs.mid_term_score,
                        'termscore':gs.end_term_score,
                        'remark':gs.grade,
                        'position':gs.subposition}
                        stlist.append(kk)
        except:
            for j in Student.objects.filter(admitted_session = session,
                admitted_class = klass,gone = False).order_by('fullname'):
                if StudentAcademicRecord.objects.filter(student = j,session = session,term = term):
                    st = StudentAcademicRecord.objects.get(student = j,session = session,term = term)
                    if SubjectScore.objects.filter(academic_rec = st,klass = st.klass,subject = subject,session = session,subject_group=arm,term =term):
                        gs = SubjectScore.objects.get(academic_rec = st,
                            klass = st.klass,
                            subject = subject,
                            session = session,
                            subject_group=arm,
                            term =term)

                        kk = {'arm1':j.admitted_arm,
                        'klass':j.admitted_class,
                        'id':gs.id,
                        'admissionno':j.admissionno,
                        'fullname':j.fullname,
                        'sex':j.sex,
                        'subject':gs.subject,
                        'term':str(term),
                        'first_ca':gs.first_ca,
                        'unified_test':gs.unified_test,
                        'second_ca':gs.second_ca,
                        'third_ca':gs.third_ca,
                        'mid_term':gs.mid_term_score,
                        'termscore':gs.end_term_score,
                        'remark':gs.grade,
                        'position':gs.subposition}

                        stlist.append(kk)

        if reporttype == "Mid term":
            return render(request,'reportsheet/printcamid.html',{'data':stlist,'name1':name1,'session':session,'klass':klass,'arm':arm,'subject':subject,'term':term,'teacher':str(user.staffname).title(),'school':school})
        else:
            return render(request,'reportsheet/printca.htm',{'data':stlist,'name1':name1,'session':session,'klass':klass,'arm':arm,'subject':subject,'term':term,'teacher':str(user.staffname).title(),'school':school})


    else:
        return HttpResponseRedirect('/login/')






@csrf_exempt
def getterm(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)

                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                kk = []
                sdic = {}

                data = tblterm.objects.filter(branch =user['branch'], session=user['sessions'], status=1)


                for j in data:
                    j = j.term
                    #print j
                    s = {j:j}
                    sdic.update(s)
                klist = sdic.values()
                # klist.sort()
                for p in klist:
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



@csrf_exempt
def getclass(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)

                staff = tblstaff.objects.get(branch=user['branch'],email=varuser,status=1)

                post = request.POST.copy()
                acccode = post['userid']
                term = acccode
                kk = []
                sdic = {}

                data = tblsubjectteacher.objects.filter(branch=user['branch'], staffrec=staff,status = 1,session = user['sessions'],term=term).order_by('room')
                for j in data:
                    j = j.room.stream.stream_alias
                    s = {j:j}
                    sdic.update(s)

                # data1= groupteacher.objects.filter(teachername = varuser,status = 'ACTIVE',session = state).order_by('klass')
                # for j in data1:
                #     j = j.klass
                #     s = {j:j}
                #     sdic.update(s)

                klist = sdic.values()
                for p in klist:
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

@csrf_exempt
def getarmgroup(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)

                staff = tblstaff.objects.get(branch=user['branch'],email=varuser,status=1)

                post = request.POST.copy()
                acccode = post['userid']
                term,klass = acccode.split(':')

                kkk = tblbusinessstream.objects.get(branch=user['branch'],stream_alias = klass)

                kk = []
                sdic = {}
                data = tblsubjectteacher.objects.filter(branch=user['branch'],session = user['sessions'], term=term,stream=kkk,status = 1, staffrec=staff)

                for j in data:
                    j = j.room.room
                    #print j
                    s = {j:j}
                    sdic.update(s)

                # data1 = groupteacher.objects.filter(teachername = varuser,status = 'ACTIVE',session = session,klass = klass).order_by('group')
                # for j in data1:
                #     j = j.group
                #     #print j
                #     s = {j:j}
                #     sdic.update(s)

                klist = sdic.values()

                for p in klist:
                    kk.append(p)

                # kk=['wale']#.count()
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
def getsubject(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)

                staff = tblstaff.objects.get(branch=user['branch'],email=varuser,status=1)

                post = request.POST.copy()
                acccode = post['userid']
                #state = acccode
                #print acccode
                klass,arm,term = acccode.split(':')
                # term='First'
                kkk = tblbusinessstream.objects.get(branch=user['branch'],stream_alias = klass)

                room= tblbusinessstreamrooms.objects.get(branch= user['branch'],stream=kkk,room = arm)




                kk = []
                sdic = {}
                data = data = tblsubjectteacher.objects.filter(staffrec=staff,branch=user['branch'],session = user['sessions'], term=term,stream=kkk,room=room,status = 1)
                for j in data:
                    j = j.subject
                    #print j
                    s = {j:j}
                    sdic.update(s)

                # data1 = groupteacher.objects.filter(teachername = varuser,status = 'ACTIVE',session = session,klass = klass,group = arm)
                # for j in data1:
                #     j = j.subject
                #     #print j
                #     s = {j:j}
                #     sdic.update(s)


                klist = sdic.values()
                for p in klist:
                   # print 'The Subject :',p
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



@csrf_exempt
def getrep(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)

                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                kk = []
                sdic = {}

                data = tblreportsheet.objects.filter(branch =user['branch'], status=1)


                for j in data:
                    j = j.reportsheet
                    #print j
                    s = {j:j}
                    sdic.update(s)
                klist = sdic.values()
                # klist.sort()
                for p in klist:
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


@csrf_exempt
def getallstudent(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)

                staff = tblstaff.objects.get(branch=user['branch'],email=varuser,status=1)
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,arm,term, subject,reporttype= acccode.split(':')
                stlist = []

                stlist_end = []

                bstream = tblbusinessstream.objects.get(branch=user['branch'],stream_alias = klass)

                room= tblbusinessstreamrooms.objects.get(branch= user['branch'], stream=bstream,room = arm)


                stuk = tblStudentAcademicRecord.objects.filter(branch=user['branch'], admitted_session = user['sessions'],
                    term = term,  admitted_class = klass, admitted_arm = arm,gone=False)



                data9 = tblsubjectteacher.objects.filter(branch=user['branch'],session=user['sessions'],term=term, subject=subject, staffrec= staff,
                    stream = bstream, room =room)

                data2 = data9.count()
                msg=[]

                if data2 > 0:
                    data2=data9.get()

                    for j in stuk:

                        try:

                            fd = tblsubjectScores.objects.get(branch=user['branch'],
                                academic_rec = j,  subject = subject,classroom = room)
                        except:
                            tblsubjectScores.objects.filter(academic_rec__in=stuk).update(classroom=room)

                            # mmm = tblsubjectScores.objects.filter(academic_rec = j)
                            # dd = {'teacher':data2,'subjectscore':mmm,'student':j}
                            # msg.append(dd)
                            # return render(request,'reportsheet/selectloan.html',{'msg':msg,'arm':arm})




                        raw_data = fd.midterm_data

                        # Step 1: Organize by index
                        grouped = {}
                        for key, value in raw_data.items():
                            base, index = key.rsplit('_', 1)
                            if index not in grouped:
                                grouped[index] = {}
                            grouped[index][base] = value

                        # Step 2: Sort by index
                        sorted_rows = [grouped[i] for i in sorted(grouped.keys(), key=int)]

                        h={'name':fd,'details':sorted_rows}


                        stlist.append(h)




                        raw_data_end = fd.endterm_data

                        # Step 1: Organize by index
                        grouped1 = {}
                        for key, value in raw_data_end.items():
                            base, index = key.rsplit('_', 1)
                            if index not in grouped1:
                                grouped1[index] = {}
                            grouped1[index][base] = value

                        # Step 2: Sort by index
                        sorted_rows_end = [grouped1[i] for i in sorted(grouped1.keys(), key=int)]

                        h={'name':fd,'details':sorted_rows_end}


                        stlist_end.append(h)



                    if reporttype=='Mid term':

                        return render(request,'reportsheet/mid.html',{'data':stlist,
                            'subject':subject,
                            'term':term,
                            'klass':klass,
                            'arm':arm,
                            'report':reporttype})


                    elif reporttype=='End term':

                        return render(request,'reportsheet/endterm.html',{'data':stlist_end,
                            'subject':subject,
                            'term':term,
                            'klass':klass,
                            'arm':arm,
                            'report':reporttype})


                else:
                    varerr='User not asigned for the term'
                    return render(request,'reportsheet/notallowed.html',{'varerr':varerr})

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')




@csrf_exempt
def getsubjectscore1(request):
        if  "userid" in request.session:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                if request.method == 'POST':
                    varuser = request.session['userid']
                    user=ratifyuser(varuser)
                    post = request.POST.copy()
                    acccode = post['userid']
                    vid,reporttype,klass= acccode.split(':')
                    getdetails = tblsubjectScores.objects.get(id = vid)
                    bsec = getbusiness_section(user['branch'],klass)
                    dent = tblde.objects.get(branch=user['branch'],section=bsec['bsec'])

                    if dent.status == 1:

                        if reporttype=='Mid term':

                            stlist=[]

                            raw_data = getdetails.midterm_data

                            grouped = {} # Step 1: Organize by index
                            for key, value in raw_data.items():
                                base, index = key.rsplit('_', 1)
                                if index not in grouped:
                                    grouped[index] = {}
                                grouped[index][base] = value

                            sorted_rows = [grouped[i] for i in sorted(grouped.keys(), key=int)]# Step 2: Sort by index

                            h={'name':getdetails,'details':sorted_rows}


                            stlist.append(h)


                            return render(request,'reportsheet/edit_midterm_ca.html',
                                {'getdetails':stlist,'ak':reporttype})




                        elif reporttype=='End term':
                            stlist_end=[]

                            raw_data_end = getdetails.endterm_data

                            grouped = {}  # Step 1: Organize by index
                            for key, value in raw_data_end.items():
                                base, index = key.rsplit('_', 1)
                                if index not in grouped:
                                    grouped[index] = {}
                                grouped[index][base] = value


                            sorted_rows_end = [grouped[i] for i in sorted(grouped.keys(), key=int)] # Step 2: Sort by index

                            mid_ass = tblassesmentout.objects.get(branch=user['branch'],section=bsec['bsec'],reportsheet='Mid term')

                            h={'name':getdetails,'details':sorted_rows_end,'mid':mid_ass}

                            stlist_end.append(h)

                            return render(request,'reportsheet/edit_endterm_ca.html',
                                {'getdetails':stlist_end,'ak':reporttype})


                    else :
                        return render(request,'reportsheet/noedit.html')


                else:
                    gdata = ""
                    return render(request,'index.html',{'gdata':gdata})
            else:

                gdata = ""
                return render(request,'getlg.htm',{'gdata':gdata})
        else:
            return HttpResponseRedirect('/login/')


def editcas2bothtypespp(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)


        rec=tblsubjectScores.objects.get(branch=user['branch'], id=vid)

        if request.method == 'POST':

            klass=rec.academic_rec.admitted_class
            arm=rec.academic_rec.admitted_arm
            session=user['sessions']
            term=rec.academic_rec.term
            rep=request.POST['report']
            subject=request.POST['subject']

            lp=[]
            total=0

            bsec = getbusiness_section(user['branch'],klass)

            tr = tblassesmentout.objects.filter(branch=user['branch'],
            section= bsec['bsec'])

            if tr.count() == 2:
                wef_mid= tr.get(reportsheet='Mid term')
                wef_mid=wef_mid.score
                wef_end= tr.get(reportsheet='End term')
                wef_end=wef_end.score



            dept=rec.academic_rec.subclass



            psec=tblplatformsubjectdept.objects.get(dept = dept)
            psubsec=psec.subsection.subsection
            ps= tblplatformsubsections.objects.get(subsection= psubsec)

            bsubsec= tblbusinesssubsections.objects.get(branch=user['branch'], subsection= ps)



            for key , value in request.POST.items(): #name and value of the text box
                if "_" in key:
                    prefix, index = key.split('_',1)


                    if rep == 'Mid term':
                        key=next((k for k,v in rec.midterm_data.items() if v == prefix), None)

                        if key:
                            g= f"scoreM_{index}"

                            maxstr = f"maxscoreM_{index}"
                            maxscore = rec.midterm_data[maxstr]

                            if int(value) > int(maxscore):
                                rec.midterm_data[g]=0
                            else:
                                rec.midterm_data[g] = int(value)

                            rec.save()


                    else:#if end term
                        key=next((k for k,v in rec.endterm_data.items() if v == prefix), None)

                        if key:
                            g= f"scoreE_{index}"

                            maxstr = f"maxscoreE_{index}"
                            maxscore = rec.endterm_data[maxstr]

                            if int(value) > int(maxscore):
                                rec.endterm_data[g]=0
                            else:
                                rec.endterm_data[g] = int(value)
                            rec.save()


                            if 'thirdca' in request.POST:
                                thirdca=request.POST['thirdca']

                                #before saving, perform validation on the mid_term score entered
                                if thirdca <= wef_mid: #mid_ass.score :
                                    thirdca=thirdca
                                else:
                                    thirdca=0

                                rec.mid_term_score=int(thirdca)

                                rec.save()



            mid_term_stats(user['branch'],bsec['bsec'],bsec['bsubsec'],rec, wef_mid)
            end_term_stats(user['branch'],bsec['bsec'],bsec['bsubsec'],rec, wef_end)

            # dddt = datetime.time.now()

            mytime = datetime.datetime.now().time()


            pp = tblrunp.objects.filter(branch=user['branch'] ,
                    session = user['sessions'],
                    klass=klass,
                    term=term,
                    arm=arm,
                    reportsheet=rep)

            pp_count= pp.count()

            if pp_count==1:
                pp = pp.get(term=term)
                pp.branch =user['branch']
                pp.subject=subject
                pp.time=mytime
                pp.status=1
                pp.save()

            elif pp_count==0:
                tblrunp_code = generate_code()
                tblrunp(branch =user['branch'],session = session,
                        subject=subject,
                        time=mytime,
                        klass=klass,
                        status=1,
                        term=term,
                        tblrunp_code=tblrunp_code,
                        arm=arm, reportsheet=rep).save()


            pp = tblrunp.objects.get(branch=user['branch'] , session = user['sessions'],
                klass=klass,  term=term,arm=arm,reportsheet=rep)


            return HttpResponseRedirect('/reportsheet/dataentryredirect/' + pp.tblrunp_code + "/")


        else:
            form = caform()
            return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')




def primary_url(request,vid):

    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)
        stlist=[]
        stlist_end=[]



        pp = tblrunp.objects.get(tblrunp_code=vid)
        rep=pp.reportsheet


        bstream = tblbusinessstream.objects.get(branch=user['branch'],stream_alias = pp.klass)

        room= tblbusinessstreamrooms.objects.get(branch= user['branch'],
            stream=bstream,room = pp.arm)


        ccc = tblclassteacher.objects.filter(branch= user['branch'],room =room, session = pp.session)


        ddd  = tblStudentAcademicRecord.objects.filter(branch=user['branch'],
            admitted_session = user['sessions'],
            term = pp.term,
            admitted_class = pp.klass,
            admitted_arm = pp.arm,gone=False)



        for j in ddd:

            fd = tblsubjectScores.objects.get(branch=user['branch'],
                academic_rec = j, classroom = room, subject = pp.subject )

            raw_data_mid = fd.midterm_data


            grouped = {}# Step 1: Organize by index
            for key, value in raw_data_mid.items():
                base, index = key.rsplit('_', 1)
                if index not in grouped:
                    grouped[index] = {}
                grouped[index][base] = value


            sorted_rows = [grouped[i] for i in sorted(grouped.keys(), key=int)] # Step 2: Sort by index

            h={'name':fd,'details':sorted_rows}


            stlist.append(h)




            raw_data_end = fd.endterm_data


            grouped = {} # Step 1: Organize by index
            for key, value in raw_data_end.items():
                base, index = key.rsplit('_', 1)
                if index not in grouped:
                    grouped[index] = {}
                grouped[index][base] = value


            sorted_rows_end = [grouped[i] for i in sorted(grouped.keys(), key=int)] # Step 2: Sort by index

            h={'name':fd,'details':sorted_rows_end}


            stlist_end.append(h)


        if rep == 'Mid term':
            if ccc.count()> 0:
                return render(request,'reportsheet/casecond_cl.htm',{'varuser':user['varuser'],'company':user['company'],
                    'data':stlist,
                    'session':user['sessions'],
                    'klass':pp.klass,
                    'arm':pp.arm,
                    'subject':pp.subject,
                    'term':pp.term,'rep':rep})

        else:
            return render(request,'reportsheet/casecond_t.htm',{'varuser':user['varuser'],'company':user['company'],
                'data':stlist_end,
                'session':user['sessions'],
                'klass':pp.klass,
                'arm':pp.arm,
                'subject':pp.subject,
                'term':pp.term,'rep':rep})




def commentca(request):
    if  "userid" in request.session:
        varuser=request.session['userid']
        user=ratifyuser(varuser)
        if user['classteacher']:
            varerr=''
            return render(request,'reportsheet/entcom.html',{
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'session':user['sessions'],
                    'varerr':varerr})

        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')


    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def homeroomrpeport(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                kk = []
                sdic = {}


                if user['admin']:

                    bstr = tblbusinessstream.objects.filter(branch= user['branch'])
                    for j in bstr:
                        kk.append(j.stream_alias)




                elif user['classteacher']:
                    data = tblclassteacher.objects.filter(branch=user['branch'],staffrec=user['staff'],
                        status = 1,session = user['sessions'])

                    for j in data:
                        j = j.room.stream.stream_alias
                        s = {j:j}
                        sdic.update(s)
                    klist = sdic.values()
                    for p in klist:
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



@csrf_exempt
def homeroomklass(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                kk = []
                sdic = {}


                if user['classteacher']:


                    data = tblclassteacher.objects.filter(branch=user['branch'],staffrec=user['staff'],
                        status = 1,session = user['sessions'])

                # elif user['admin']:

                #     data = tblclassteacher.objects.filter(branch=user['branch'],staffrec=user['staff'],
                #         status = 1,session = user['sessions'])

                for j in data:
                    j = j.room.stream.stream_alias
                    s = {j:j}
                    sdic.update(s)
                klist = sdic.values()
                for p in klist:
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

@csrf_exempt
def getarmaff(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()

                acccode = post['userid']

                kk = []
                dd=[]
                sdic = {}


                if user['admin']:


                    bstr = tblbusinessstream.objects.get(branch= user['branch'],stream_alias=acccode)
                    bstrm = tblbusinessstreamrooms.objects.filter(branch= user['branch'],stream=bstr)

                    for j in bstrm:
                        kk.append(j.room)



                elif user['classteacher']:
                    data = tblclassteacher.objects.filter(branch=user['branch'],staffrec=user['staff'],
                        status = 1,session = user['sessions'])



                    n=0

                    for d in data:
                        klass = d.room.stream.stream_alias
                        arm = d.room.room
                        f=f"{klass}_{n}"
                        sdic[f]=arm

                        s=f"{acccode}_{n}"

                        key=next((v for k,v in sdic.items() if k == s), None)
                        kk.append(key)


                        n +=1
                    kk = [k for k in kk if k != None]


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
def stucom(request):  #this needs updating
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,arm,term,ca = acccode.split(':')
                #print klass
                data = []

                getstu= tblStudentAcademicRecord.objects.filter(branch=user['branch'], admitted_session = session,
                    term = term, admitted_class = klass, admitted_arm = arm,gone=False)

                if getstu.count() > 0:
                    for p in getstu:
                        comm = p
                        affec = AffectiveSkill.objects.get(branch= user['branch'], academic_rec = comm)
                        psyco = PsychomotorSkill.objects.get(branch= user['branch'],academic_rec = comm)



                        stdic = {'studentinfo':p,'comment':comm,'affective':affec,'psyco':psyco}
                        data.append(stdic)

                    if ca=='Mid term':
                        return render(request,'reportsheet/comca_mid.html',{'ca':ca,
                        'klass':klass,'data':data,'session':session,'term':term,'arm':arm
                        })

                    elif ca=='End term':
                        return render(request,'reportsheet/comca_end.html',{'ca':ca,
                        'klass':klass,'data':data,'session':session,'term':term,'arm':arm
                        })
                else:
                    msg = 'NO RECORDS FOUND'
                    return render(request,'reportsheet/selectloan.html',{'msg':msg})

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getcommentca(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user =ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                vid,ca =acccode.split(':')
                getdetails = tblStudentAcademicRecord.objects.get(branch=user['branch'], id = vid)
                klass = getdetails.admitted_class



                bstream= tblbusinessstream.objects.get(branch=user['branch'], stream_alias = klass )

                psec= bstream.section.section.section

                psec= tblplatformsections.objects.get(section=psec)

                bsec = tblbusinesssections.objects.get(section=psec, branch=user['branch'],  status = 1)

                dent = tblde.objects.get(branch=user['branch'], section =bsec,status=1,)



                if dent.status == 1:
                    if ca == 'Mid term':
                        return render(request,'reportsheet/editcompop_mid.html',{'ca':ca,'getdetails':getdetails })
                    elif ca=='End term':
                        return render(request,'reportsheet/editcompop_end.html',{'ca':ca,'getdetails':getdetails})

                else :
                    return render(request,'reportsheet/noedit.html')

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

@csrf_exempt
def editcommentca1(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)
        varerr =''
        getdetails = ''
        if request.method == 'POST':
            comments = request.POST['comment']
            reporttype = request.POST['ca']
            getdetails = tblStudentAcademicRecord.objects.filter(branch=user['branch'], id = vid)

            if reporttype == 'Mid term':
                getdetails.update(teacher_comment_mid=comments)

            elif reporttype=='End term':
                getdetails.update(teacher_comment_end=comments)

            return HttpResponseRedirect('/reportsheet/ca_comments/')
    else:
        return HttpResponseRedirect('/login/')

def editcomment(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user =ratifyuser(varuser)
        varerr =''
        getdetails = ''
        if request.method == 'POST':
            comments = request.POST['class_teacher_comment']
            absent = request.POST['noabsent']


            getdetails = tblStudentAcademicRecord.objects.get(branch=user['branch'], id = vid)

            term = getdetails.term

            getdetails.days_present = int(getdetails.days_open) - int(absent)
            getdetails.teacher_comment_end = comments
            getdetails.days_absent = absent
            getdetails.save()

            return HttpResponseRedirect('/reportsheet/ca_comments/')
        else:
            form = caform()
        return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')




@csrf_exempt
def getprogress(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user =ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                vid,ca =acccode.split(':')
                getdetails = tblStudentAcademicRecord.objects.get(branch=user['branch'], id = vid)
                klass = getdetails.admitted_class


                df = tblsubjectScores.objects.filter(branch= user['branch'], academic_rec = getdetails)


                bstream= tblbusinessstream.objects.get(branch=user['branch'], stream_alias = klass )

                psec= bstream.section.section.section

                psec= tblplatformsections.objects.get(section=psec)

                bsec = tblbusinesssections.objects.get(section=psec, branch=user['branch'],  status = 1)



                dent = tblde.objects.get(branch=user['branch'], section =bsec,status=1,)



                if dent.status == 1:
                    if ca == 'Mid term':
                        return render(request,'reportsheet/progress.html',{'ca':ca,'getdetails':getdetails,'subject':df })
                    elif ca=='End term':
                        return render(request,'reportsheet/progress_end.html',{'ca':ca,'getdetails':getdetails,'subject':df})

                else :
                    return render(request,'reportsheet/noedit.html')

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def getstudentacademic1(request):#*******************now
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = StudentAcademicRecord.objects.get(id = acccode)
                academic = SubjectScore.objects.filter(academic_rec = getdetails).order_by('num')
                return render(request,'reportsheet/academicrecord.html',{'getdetails':getdetails,'academic':academic})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



def wel2(request): #corect grading

    if  "userid" in request.session:

        term1 ='Third'
        session1 = '2021/2022'

        k = Student.objects.filter(admitted_session=session1,gone=False,third_term=1)

        for h in k:
            # try:
            di = StudentAcademicRecord.objects.get(student=h,term=term1)
            sdf = SubjectScore.objects.filter(academic_rec=di)

            for kj in sdf:
                subject1=kj.subject
                kj.save()

    else:
        return HttpResponseRedirect('/login/')


def welw(request):
    klass=['JS 1', 'JS 2', 'JS 3']
    armz= ['A','B','C']

    all_subjcts = Subject.objects.filter(category = 'JS')



    for k in klass:

        for arm in armz:

            all_students= Student.objects.filter(admitted_session='2021/2022',
                admitted_class = k,
                admitted_arm=arm,
                gone=0,
                second_term=1, )

         ########## Addresssing mid term scores***************8


            for s in all_students:

                admno1 = s.admissionno
                klass1 = s.admitted_class
                arm1 = s.admitted_arm
                session1 = s.admitted_session
                term1 = 'Second'


                myrec = StudentAcademicRecord.objects.get(student=s,
                    term=term1,
                    klass=k,
                    arm=arm,
                    session=session1)

                for subj in all_subjcts:
                    mysubject = SubjectScore.objects.get(academic_rec = myrec,
                        term = 'Second',
                        subject=subj.subject,
                        klass=klass1,
                        arm=arm1,
                        session='2021/2022')

                    mid_term = mysubject.first_ca  +  mysubject.second_ca + mysubject.third_ca
                    mysubject.mid_term_score = mid_term
                    mysubject.save()

                    # msg = mysubject.mid_term_score                  return render(request,'reportsheet/selectloan.html',{'msg':msg})

           ##### studentaveragemid(admno1,term1,session1,klass1,arm1)*************

                subjectcnt = SubjectScore.objects.filter(academic_rec = myrec,
                    term = term1)

                totsub = subjectcnt.count()

                subcount = subjectcnt.aggregate(Sum('mid_term_score'))

                casum = subcount['mid_term_score__sum']

                staver=casum/int(totsub)

                myrec.stu_ave1=staver

                myrec.save()

         ########## classaveragemid(klass1,session1,term1,arm1)***************8


            acaderecp=StudentAcademicRecord.objects.filter(klass=k,
                session='2021/2022',
                arm=arm,
                term= 'Second')


            casum=0
            totsub=0
            midsum=0


            for dff in acaderecp:
                mysubject = SubjectScore.objects.filter(academic_rec = dff,
                    term = 'Second',klass=k,arm=arm,session='2021/2022')

                totsubject = mysubject.count()
                midsum =mysubject.aggregate(Sum('mid_term_score'))
                midsum = midsum['mid_term_score__sum']
                totsub=totsub+totsubject
                casum=casum+ midsum

            clasAve=casum/int(totsub)

            acaderecp.update(class_ave1=clasAve)
                # for subject1 in all_subjcts:
                #     subjectaveragemid(term1,session1,klass1,arm1,subject1)

    msg='DONE'

    return render(request,'reportsheet/selectloan.html',{'msg':msg})





def mysubjects(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        if request.method=='POST':
            form = studentform(request.POST)
            return HttpResponseRedirect("/reportsheet/student/my_subject_page/")

        else:
            form= studentform()
        return render(request,'reportsheet/subjectpage.html',{'form':form,'varuser':varuser})
    else:
        return HttpResponseRedirect('/login/')




def mysubjectpage(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        if request.method=='POST':
            form = stuform(request.POST)
            if form.is_valid():
                session=form.cleaned_data['session']
                term = form.cleaned_data['term']
                try:
                    chk=tblcf.objects.get(session=session,term=term)
                    chkdate = chk.deadline
                except:
                    chkdate = date
                #if date<= chkdate:
                #    return render(request,'reportsheet/checkback.html',{'ckk':chkdate})
                data=Student.objects.get(fullname=varuser.upper(),admitted_session=currse,gone=False)
                replist=[]
                if StudentAcademicRecord.objects.get(student=data,term=term):
                    acaderec=StudentAcademicRecord.objects.filter(student=data,term=term)
                    subsco=SubjectScore.objects.filter(academic_rec=acaderec).order_by('subject_teacher')
                    return render(request,'reportsheet/mysubjects.html',{'getdetails':subsco,
                        'varuser':varuser,
                        'data':data,
                        'term':term,
                        'stuid':data.id,
                        'ckk':chkdate})
    else:
        return HttpResponseRedirect('/login/')




def my_results(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        user = ratifystudent(varuser)

        return render(request,'reportsheet/resultpage.html',{
            'varuser':user['varuser'],
            'company':user['company'],
            'session':user['sessions']})

    else:

        return HttpResponseRedirect('/login/')




def my_results_page(request):#bfc
    if 'userid' in request.session:
        varuser=request.session['userid']
        user=ratifystudent(varuser)
        folder_code = user['branch'].branch_code
        if request.method=='POST':

            session=request.POST['session']
            report = request.POST['reporttype']
            term= request.POST['term']


            chk=tblresult.objects.filter(branch=user['branch'],session=session,reportsheet=report, term=term)

            if chk.count() ==0:
                varerr= 'Date not set, contact your home room teacher'
                return render(request,'reportsheet/notset.html',{'varerr':varerr})

            chk=chk.get()
            chkdate = chk.deadline
            date1= datetime.date.today()

            if date1 < chkdate:
                msg = f"Results are being compiled, kindly check back on {chkdate}"
                return render(request,'reportsheet/checkback.html',{'varuser':varuser,'msg':msg})




            student = tblstudents.objects.filter(admissionno=varuser, gone = False)



            allstuinfo  = tblStudentAcademicRecord.objects.filter(student__in=student, admitted_session=session)



            if allstuinfo.count() == 0:
                msg = f"No records found for {session} "
                return render(request,'reportsheet/selectloan_student.html',{'msg':msg})




            acaderec=allstuinfo.get(term=term)
            klass = acaderec.admitted_class
            arm=acaderec.admitted_arm
            sss = getbusiness_section(user['branch'],klass)
            getgrading = tblcognitivegrade.objects.filter(branch=user['branch'],section=sss['bsec'],subsection=sss['bsubsec']).reverse()



            nextterm = tblterm.objects.filter(branch=user['branch'], session= session)

            allpsycho = PsychomotorSkill.objects.filter(academic_rec__in = allstuinfo)

            allaffective= AffectiveSkill.objects.filter(academic_rec__in = allstuinfo)
            # affective_data =affective.affective_data

            allsubsco = tblsubjectScores.objects.filter(academic_rec__in = allstuinfo,term_score__gt=5)
            # totsub = subsco.count()


            mytime= datetime.datetime.now().time()

            if report== 'End term':

                gh = tblrunp.objects.filter(branch=user['branch'] ,
                        session = session,
                        klass=klass,
                        term=term,
                        arm=arm,
                        reportsheet='End term')

                gh_count =gh.count()


                if gh_count == 1:
                    gh_new = gh.get(branch=user['branch'],session=session,
                        klass=klass,
                        arm=arm,
                        term=term,
                        reportsheet='End term')

                    if gh_new.status == True:
                        endtermstarts(user['branch'],session,term,klass,arm)


                    gh_new.status= False
                    gh_new.time=mytime
                    gh_new.save()

                else:

                    tblrunp_code = generate_code()
                    tblrunp(branch=user['branch'] ,session = session,
                        klass=klass,
                        term=term,
                        arm=arm,
                        time=mytime,
                        tblrunp_code = tblrunp_code,
                        status = False,
                        reportsheet='End term').save()

                    endtermstarts(user['branch'],session,term,klass,arm)



                replist = []

                if term == 'Third':

                    stuinfo_term=allstuinfo.filter(term=term)

                    next_term = nextterm.get(term = 'First')
                    next_term=next_term.start_date



                    reep = THIRD_TERM_RESULTS(user,sss,nextterm,getgrading,allstuinfo,stuinfo_term,allsubsco,allaffective,allpsycho)

                    if sss['bsubsec'].subsection.subsection == 'Junior Secondary' :
                        return render(request,"reportsheet/" + folder_code + '/cummulative_j.html',
                                {'varuser':user['varuser'],
                                    'company':user['company'],
                                    'printed':date1,
                                    'replist':reep,
                                    'term':term.upper(),
                                    'next_term':next_term})



                    if sss['bsubsec'].subsection.subsection == 'Senior Secondary' :
                        return render(request,"reportsheet/" + folder_code + '/cummulative_s.html',
                                {'varuser':user['varuser'],
                                    'company':user['company'],
                                    'printed':date1,
                                    'replist':reep,
                                    'term':term.upper(),
                                    'next_term':next_term})


                    else :
                        return render(request,"reportsheet/" + folder_code + '/cummulative.html',
                                {'varuser':user['varuser'],
                                    'company':user['company'],
                                    'printed':date1,
                                    'replist':reep,
                                    'term':term.upper(),
                                    'next_term':next_term})


                else:

                    acaderec=allstuinfo.get(term=term)

                    affective=allaffective.get(academic_rec =acaderec)
                    affective_data =affective.affective_data

                    psycho=allpsycho.get(academic_rec=acaderec)
                    subsco=allsubsco.filter(academic_rec=acaderec)

                    if term == 'First':
                        next_term = nextterm.get(term = 'Second')
                        next_term=next_term.start_date


                    if term == 'Second':
                        next_term = nextterm.get(term = 'Third')
                        next_term=next_term.start_date




                    my_grade = tblcognitivegrade.objects.get(branch=user['branch'],section=sss['bsec'],  subsection=sss['bsubsec'],
                        start__lte = acaderec.stu_ave_end, end__gte = acaderec.stu_ave_end)

                    attendance = subsco.aggregate(term_score = Sum('term_score'))
                    rtotal = attendance['term_score']



                    jdic = {'studentinfo':acaderec,
                                'stu_grade': my_grade.grade,
                                'sycho':psycho,
                                'affective_data':affective_data,
                                'grading':getgrading,
                                'printed':date1,
                                'subject':subsco,
                                'totalmark':rtotal}

                    replist.append(jdic)



                    if sss['bsubsec'].subsection.subsection == 'Junior Secondary' :
                        return render(request,"reportsheet/" + folder_code + '/my_results.html',
                                {'varuser':user['varuser'],
                                    'company':user['company'],
                                    'printed':date1,
                                    'replist':replist,
                                    'term':term.upper(),
                                    'next_term':next_term})



                    if sss['bsubsec'].subsection.subsection == 'Senior Secondary' :
                        return render(request,"reportsheet/" + folder_code + '/my_results_s.html',
                                {'varuser':user['varuser'],
                                    'company':user['company'],
                                    'printed':date1,
                                    'replist':replist,
                                    'term':term.upper(),
                                    'next_term':next_term})


                    else :
                        return render(request,"reportsheet/" + folder_code + '/my_results.html',
                                {'varuser':user['varuser'],
                                    'company':user['company'],
                                    'printed':date1,
                                    'replist':replist,
                                    'term':term.upper(),
                                    'next_term':next_term})




            elif report== 'Mid term' :


                acaderec = StudentAcademicRecord.objects.get(student = student,term = term)
                sycho = PsychomotorSkill.objects.get(academic_rec = acaderec)#,term=term)
                # affective= AffectiveSkill.objects.get(academic_rec=student)#,term=term)
                subsco = SubjectScore.objects.filter(academic_rec = acaderec).order_by('num')
                totsub = subsco.count()

                replist = []
                totsub = 0
                msublist = []
                stustat=[]
                stave=acaderec.stu_ave1 * 5 #student ave based on mid term
                clave =acaderec.class_ave1 * 5  #student ave based on end term


                if varbeg == 'S':
                    remark = studentaveragedrader(float(stave))
                elif varbeg=='J':
                    remark = juniorgrade(float(stave))
                remark=remark['grade']



                stat={'stave':stave,'clave':clave,'st_grade':remark}
                stustat.append(stat)

                for jj in subsco:  ###grade each subject..............................
                    mymid = int(jj.mid_term_score) * 5
                    if varbeg == 'S':
                        remark = seniorgrade(float(mymid))
                    elif varbeg=='J':
                        remark = juniorgrade(float(mymid))
                    msub = {'subject':jj.subject,
                    'mid_term':jj.mid_term_score,
                    'totalperc':mymid,
                    # 'totalperc':locale.format("%.0f",mymid,grouping=True),
                    'remark':remark['remark'],
                    'grade':remark['grade'],
                    'teacher':jj.subject_teacher}
                    msublist.append(msub)

                #****************all i need in report******************************
                jdic = {'date':date,
                # 'codi':codi,
                'studentinfo':student,
                'stat':stustat,

                'pyscho':sycho,
                'academic':acaderec,
                'subject':msublist,
                'school':school}
                replist.append(jdic)

                return render_to_response('assessment/midterm.html',{'session':session,
                    'form':form,
                    'varuser':varuser,
                    # 'varerr':varerr,
                    'replist':replist,
                    'term':term.upper()})


        else:
            form = studentresultform()
            return render_to_response('assessment/resultpage.html',{'varuser':varuser,'form':form})

    else:
        return HttpResponseRedirect('/login/')



def my_broad_page(request):
    if 'userid' in request.session:
        varuser=request.session['userid']

        if request.method=='POST':
            form = studentbroadform(request.POST)
            if form.is_valid():
                session=form.cleaned_data['session']
                # report = form.cleaned_data['report']
                term= request.POST['term']
                school=School.objects.get(id =1)


                if term == 'First':
                    next_term = tblterm.objects.get(term = 'Second')
                    next_term=next_term.start_date

                    try:

                        student = Student.objects.get(admitted_session =session,
                            first_term = 1,
                            fullname=varuser,
                            gone = False)

                    except:
                        msg = 'You do not have first term records'
                        return render(request,'reportsheet/selectloan_student.html',{'msg':msg,'user':varuser})


                    addklass=student.admitted_class
                    varbeg=addklass[0]
                    getgrading = gradingsys.objects.filter(classsub__startswith = varbeg)


                    try:
                        chk=tblresult.objects.get(session=session,reportsheet='End term', term=term)
                    except:
                        varerr= 'Date not set, contact your home room teacher'
                        return render(request,'reportsheet/notset.html',{'varerr':varerr})

                    chkdate = chk.deadline

                    if date < chkdate:
                        msg = 'Results are being compiled, kindly check back on'
                        msg2 = chk.deadline
                        return render(request,'reportsheet/checkback.html',{'varuser':varuser,'msg':msg,'msg1':msg2})


                    acaderec = StudentAcademicRecord.objects.get(student = student,term = term)
                    sycho = PsychomotorSkill.objects.get(academic_rec = acaderec)#,term=term)
                    # affective= AffectiveSkill.objects.get(academic_rec=student)#,term=term)
                    subsco = SubjectScore.objects.filter(academic_rec = acaderec).order_by('num')
                    totsub = SubjectScore.objects.filter(academic_rec = acaderec).count()


                    if varbeg == 'S':
                        my_grade = studentaveragedrader(float(acaderec.stu_ave2))  #grading student average
                    elif varbeg=='J':
                        my_grade = juniorgrade(float(acaderec.stu_ave2))
                    my_grade=my_grade['grade']


                    replist = []

                    classtot = 0
                    totsub = 0
                    totalmarkcount = 0

                    totalmark2 = 0
                    totalmark = SubjectScore.objects.filter(academic_rec = acaderec).aggregate(Sum('end_term_score'))
                    totalmark2 = totalmark['end_term_score__sum']
                    rtotal = int(totalmark2) #total of term scores from all subject

                    jdic = {'school':school,
                    'studentinfo':student,
                    'stu_grade': my_grade,
                    'sycho':sycho,
                    'grading':getgrading,
                    'academic':acaderec,
                    'subject':subsco,
                    'totalmark':rtotal}
                    replist.append(jdic)




                    return render(request,'reportsheet/firstbroad.html',{'varuser':varuser,
                            'school':school,
                            'date':date,
                            # 'varerr':varerr,
                            'replist':replist,
                            'term':term,
                            'next_term':next_term})




                if term =='Second':

                    next_term = tblterm.objects.get(term = 'Third')
                    next_term=next_term.start_date


                    try:

                        student = Student.objects.get(admitted_session =session,
                            second_term = 1,fullname=varuser,
                            gone = False)

                    except:
                        msg = 'You do not have Second term records'
                        return render(request,'reportsheet/selectloan_student.html',{'msg':msg,'user':varuser})

                    addklass=student.admitted_class
                    varbeg=addklass[0]
                    getgrading = gradingsys.objects.filter(classsub__startswith = varbeg)


                    try:
                        chk=tblresult.objects.get(session=session,reportsheet='End term', term=term)
                    except:
                        varerr= 'Date not set, contact your home room teacher'
                        return render(request,'reportsheet/notset.html',{'varerr':varerr})

                    chkdate = chk.deadline

                    if date < chkdate:
                        msg = 'Results are being compiled, kindly check back on'
                        msg2 = chk.deadline
                        return render(request,'reportsheet/checkback.html',{'varuser':varuser,'msg':msg,'msg1':msg2})


                    acaderec = StudentAcademicRecord.objects.get(student = student,
                        term = 'Second', session=session)

                    sycho = PsychomotorSkill.objects.get(academic_rec=acaderec)

                    affective=AffectiveSkill.objects.get(academic_rec=acaderec)
                    subsco = SubjectScore.objects.filter(academic_rec = acaderec,
                        term = term, session=session).order_by('num')


                    #

                    if varbeg == 'S':
                        my_grade = studentaveragedrader(float(acaderec.stu_ave2))  #grading student average
                    elif varbeg=='J':
                        my_grade = juniorgrade(float(acaderec.stu_ave2))
                    my_grade=my_grade['grade']


                    totalmark = SubjectScore.objects.filter(academic_rec = acaderec).aggregate(Sum('end_term_score'))
                    totalmark2 = totalmark['end_term_score__sum']
                    totalmark2 = int(totalmark2)


                    replist = []

                    classtot = 0
                    totsub = 0
                    totalmarkcount = 0

                    festrec='False'

                    try:
                        acaderec1 = StudentAcademicRecord.objects.get(student =student,
                            term = 'First', session=session)
                    except:
                        festrec='True'

                    totalmark1 = 0

                    if festrec=='False': #IE FIRST TERM RECORD FOUND
                        try:
                            totalmarkk = SubjectScore.objects.filter(academic_rec = acaderec1,
                                term='First',
                                session=session).aggregate(Sum('end_term_score'))
                            totalmark1 = totalmarkk['end_term_score__sum']
                            totalmark1 = int(totalmark1)
                        except:
                            totalmark1 = 0 #total first term score

                    else:
                        totalmark1=0

                    secsublist = []
                    secdic = {}


                    for h in subsco:
                        if festrec=='True': #IE NO FIRST TERM RECORD
                            fscore = '-'
                        else:
                            try:
                                fsc = SubjectScore.objects.get(academic_rec = acaderec1,term = 'First',subject = h.subject,session=session)
                                fsco = fsc.end_term_score
                                fscore = str(fsco)
                            except:
                                fscore = '-'


                        secdic ={'secondterm':h,'firstterm':fscore}
                        secsublist.append(secdic)

                    jdic = {'school':school,
                    'studentinfo':student,
                    'stu_grade': my_grade,
                    'sycho':sycho,
                    'affective':affective,
                    'grading':getgrading,
                    'academic':acaderec,
                    'subject':secsublist,
                    'totalmark1':totalmark1,
                    'totalmark2':totalmark2}
                    replist.append(jdic)


                    return render(request,'reportsheet/secondbroad.html',{'varuser':varuser,
                            'school':school,
                            'date':date,
                            # 'varerr':varerr,
                            'replist':replist,
                            'term':term,
                            'next_term':next_term})



                elif term == 'Third':
                    next_term = tblterm.objects.get(term = 'First')
                    next_term=next_term.start_date


                    try:
                        student = Student.objects.get(admitted_session =session,
                            third_term = 1,fullname=varuser,
                            gone = False)

                    except:
                        msg = 'You do not have Third term records'
                        return render(request,'reportsheet/selectloan_student.html',{'msg':msg,'user':varuser})

                    addklass=student.admitted_class
                    varbeg=addklass[0]
                    getgrading = gradingsys.objects.filter(classsub__startswith = varbeg)


                    try:
                        chk=tblresult.objects.get(session=session,reportsheet='End term', term=term)
                    except:
                        varerr= 'Date not set, contact your home room teacher'
                        return render(request,'reportsheet/notset.html',{'varerr':varerr})

                    chkdate = chk.deadline

                    if date < chkdate:
                        msg = 'Results are being compiled, kindly check back on'
                        msg2 = chk.deadline
                        return render(request,'reportsheet/checkback.html',{'varuser':varuser,'msg':msg,'msg1':msg2})


                    acaderec = StudentAcademicRecord.objects.get(student = student,
                        term = 'Third', session=session)

                    sycho = PsychomotorSkill.objects.get(academic_rec=acaderec)

                    affective=AffectiveSkill.objects.get(academic_rec=acaderec)
                    subsco = SubjectScore.objects.filter(academic_rec = acaderec,
                        term = term, session=session).order_by('num')

                    replist = []


                    # if report == 'End term':
                    #     dfg=0



                    firstrec='False' ##OBTAINING FIRST TERM RECORDS *******************
                    secrec='False'
                    try:
                        acaderec1 = StudentAcademicRecord.objects.get(student = student,term = 'First',session=session)
                    except:
                        firstrec='True'


                    try: ##OBTAINING SECOND TERM RECORDS *******************
                        acaderec2 = StudentAcademicRecord.objects.get(student = student,term = 'Second',session=session)
                    except:
                        secrec='True'

                    secsublist = []
                    secdic = {}

                    for h in subsco:
                        if firstrec=='True':
                            fscore = '-'
                        else:
                            fsc = SubjectScore.objects.get(session=session, academic_rec = acaderec1,term = 'First',subject = h.subject)
                            fsco = fsc.end_term_score
                            fscore = str(fsco)

                        if secrec=='True':
                            fscoret = '-'
                        else:
                            fsct = SubjectScore.objects.get(session=session, academic_rec = acaderec2,term = 'Second',subject = h.subject)
                            fscot = fsct.end_term_score
                            fscoret = str(fscot)
                        secdic ={'thirdterm':h,'firstterm':fscore,'secondterm':fscoret}
                        secsublist.append(secdic)



                    rtotals=0
                    totalmark = SubjectScore.objects.filter(academic_rec = acaderec,session = session,term = term).aggregate(Sum('end_term_score'))
                    totalmark2 = totalmark['end_term_score__sum']
                    rtotals = int(totalmark2)



                    #******total for first term*********************

                    totalmark2sec = 0
                    rtotalsec = 0


                    if firstrec=='False':# IE IF FIRST TERM RECORD IS FOUND
                        totalmarksec = SubjectScore.objects.filter(academic_rec = acaderec1,session = session,term = 'First').aggregate(Sum('end_term_score'))
                        totalmark2sec = totalmarksec['end_term_score__sum']
                        rtotalsec = int(totalmark2sec)
                    else:
                        rtotalsec = 0


                    #*******total for second term***************************
                    totalmark2sec1 = 0
                    rtotalsec1 = 0

                    if secrec=='False':#IE SECOND TERM RECORD IS FOUND
                        totalmarksec1 = SubjectScore.objects.filter(academic_rec = acaderec2,session = session,term = 'Second').aggregate(Sum('end_term_score'))
                        totalmark2sec1 = totalmarksec1['end_term_score__sum']
                        rtotalsec1 = int(totalmark2sec1)

                    else:
                        rtotalsec1 = 0

                    #*************************#annual average********************
                    totalmark24 = 0
                    rtotal4 = 0
                    totalmark4 = SubjectScore.objects.filter(academic_rec = acaderec,session = session,term = term).aggregate(Sum('annual_avg'))
                    totalmark24 = totalmark4['annual_avg__sum']
                    rtotal4 = float(totalmark24)



                    stave=subsco.count()
                    stave=rtotal4 / stave


                    if varbeg == 'S':
                        st_grade = studentaveragedrader(float(stave))  #grading student average
                    elif varbeg=='J':
                        st_grade = juniorgrade(float(stave))


                    stat={'st_grade':st_grade['grade']}




                    #**********************************************
                    jdic = {'studentinfo':student,
                    'academic':acaderec,
                    'affective':affective,
                    'sycho':sycho,
                    'subject':secsublist,
                     'st_grade':stat,
                    'totalmark':rtotals,
                    'totalmark1':rtotalsec,
                    'totalmark2':rtotalsec1,
                    'annualavg':locale.format("%.2f",rtotal4,grouping=True),
                    'getgrading':getgrading}

                    replist.append(jdic)



                    if varbeg == 'J' :

                        return render(request,'reportsheet/reprtthd.html',
                            {
                            # 'varerr':varerr,
                            'replist':replist,'school':school,'term':term,'next':next_term})

                    elif varbeg== 'S' :

                        return render(request,'reportsheet/reprtthd.html',
                            {
                            # 'varerr':varerr,
                            'replist':replist,'school':school,'term':term,'next':next_term})


            else:
                return HttpResponseRedirect('/reportsheet/student/my_broadsheet/')


        else:
            form = studentbroadform()
            return render(request,'reportsheet/broadpage.html',{'varuser':varuser,'form':form})

    else:
        return HttpResponseRedirect('/login/')




def my_scripts(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        if request.method=='POST':
            form = stuform(request.POST)
            if form.is_valid():
                session=form.cleaned_data['session']
                term=form.cleaned_data['term']
                try:
                    chk=tblcf.objects.get(session=session,term=term)
                    chkdate = chk.deadline
                except:
                    chkdate = date
                data=Student.objects.get(fullname=varuser.upper(),admitted_session=currse,gone=False)
                replist=[]
                if StudentAcademicRecord.objects.get(student=data,term=term):
                    acaderec=StudentAcademicRecord.objects.filter(student=data,term=term)
                    subsco=SubjectScore.objects.filter(academic_rec=acaderec).order_by('subject_teacher')

                else:
                    subsco= 'my head'
                    # pass

                for sub in subsco:
                    fb= sub.subject.split('-')[0]
                    fb=str(fb)
                    replist.append(fb)


                scripty=cbttrans.objects.filter(term=term,
                    student=data,
                    session=data.admitted_session,
                    subject='BASIC SCIENCE',
                    exam_type= 'Welcome back').aggregate(Sum('score'))

                add = scripty['score__sum']


                total=cbttrans.objects.filter(term=term,student=data,session=data.admitted_session, subject='BASIC SCIENCE',exam_type= 'Welcome back').count()



                script=cbttrans.objects.filter(term=term,student=data,session=data.admitted_session, subject='BASIC SCIENCE',exam_type= 'Welcome back')
                optionlist=[]
                for k in script:
                    quest=tblquestion.objects.get(id=k.qstcode, term=term,session=currse,klass=data.admitted_class,exam_type=k.exam_type,subject=k.subject)
                    opt=tbloptions.objects.filter(qstn=quest)
                    answer=tblans.objects.get(qstn=quest)
                    optdic={'question':k,'options':opt,'answer':answer}
                    optionlist.append(optdic)


                return render(request,'reportsheet/allscripts.html',{'total':total,'add':add,'getdetails':optionlist,'term':term,'data':data})

        else:
            form= stuform()
        return render(request,'reportsheet/myscripts.html',{'form':form,'varuser':varuser})
    else:
        return HttpResponseRedirect('/login/')


def myassess(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        # form= studentform()
        form= studentresultform()
        return render(request,'reportsheet/myassess.html',{'form':form,'varuser':varuser})
    else:
        return HttpResponseRedirect('/login/')


def stunotes(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        varerr='Lesson Notes'
        if request.method=='POST':
            form= myform(request.POST)
            # varerr='varerr'
            if form.is_valid():
                session=form.cleaned_data['session']
                term=form.cleaned_data['term']
                subject= form.cleaned_data['subject']
                data= Student.objects.get(admitted_session=session,fullname= varuser,gone=False)
                klass=data.admitted_class
                sett = tbltopic.objects.filter(klass = data.admitted_class,term = term, subject = subject)
                questions=[]
                for qst in sett:
                    sub=qst.subject
                    topic=qst.topic
                    note=str(qst.lessonnote)
                    note=note.split('/')[-1]
                    sett={'sub':sub,'topic':topic,'note':note}
                    questions.append(sett)
                return render(request,'reportsheet/notes.html',{'sett':questions,'varuser':varuser ,'varerr':varerr, 'session':session,'term':term,'klass':klass,'subject':subject})
        else:
            form= myform()
        return render(request,'reportsheet/stunotes.html',{'form':form,'varuser':varuser,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')


def getstusubject(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':




            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,term,varuser= acccode.split(':')
                kk = []
                sdic = {}
                stu = Student.objects.get(admitted_session=session,gone=False,fullname= varuser)
                acadec = StudentAcademicRecord.objects.get(student=stu,term=term)
                data = SubjectScore.objects.filter(academic_rec=acadec).order_by('subject')
                for j in data:
                    j = j.subject
                    s = {j:j}
                    sdic.update(s)
                klist = sdic.values()
                for p in klist:
                   # print 'The Subject :',p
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


def classlist(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        try:
            user = ClassTeacher.objects.get(username = varuser)
        except:
            if ClassTeacher.objects.filter(teachername = varuser).count() == 0 :
                return HttpResponseRedirect('/reportsheet/access-denied/')
        user = tbluserprofile.objects.get(username = varuser)
        varerr =''
        getdetails =''
        form = caform()
        # term=term
        return render(request,'reportsheet/classlist.html',{'varuser':varuser,'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')

def halfterm(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)
        folder_code = user['branch'].company.school_code
        if user['classteacher']:
            varerr =''

            if request.method == 'POST':
                    session = request.POST['sessions']
                    klass = request.POST['klass']
                    term = request.POST['term']
                    arm = request.POST['arm']


                    gh =tblrunp.objects.filter(branch=user['branch'] , session = user['sessions'],  klass=klass,
                        term=term,arm=arm,reportsheet= 'Mid term')

                    gh_count =gh.count()

                    dddt = datetime.datetime.now()
                    mytime = dddt.time()


                    if gh_count == 1:
                        gh_new = gh.get()

                        if gh_new.status == 1:
                            p=0
                            # midtermstat(session,term,klass,arm)

                        gh_new.status=0
                        # gh_new.time=mytime
                        gh_new.save()

                    else:
                        tblrunp_code = generate_code()
                        tblrunp(branch=user['branch'],
                            session = session,
                            klass=klass,
                            term=term,
                            tblrunp_code=tblrunp_code,
                            arm=arm,
                            status = 0,
                            time=mytime,
                            reportsheet='Mid term').save()

                        # midtermstat(session,term,klass,arm)



                    stuinfo = tblStudentAcademicRecord.objects.filter(branch= user['branch'],admitted_session = session,
                        term = term, admitted_class =klass,admitted_arm =arm, gone =False)


                    replist = []
                    varbeg = klass[0]


                    for j in stuinfo: #students in a class
                        psycho = PsychomotorSkill.objects.get(academic_rec = j)
                        affective = AffectiveSkill.objects.get(academic_rec = j )

                        subsco = tblsubjectScores.objects.filter(academic_rec = j)


                        msublist = []
                        stustat=[]

                        for jj in subsco: ######......................grade each subject...............................

                            #you should pick what you want rather than taking all the columns
                            msublist.append(jj)

                        #****************all i need in report******************************
                        jdic = {
                                'studentinfo':j,
                                'stat':stustat,
                                'pyscho':psycho,
                                'subject':msublist}

                        replist.append(jdic)



                    return render(request,"reportsheet/" + folder_code + '/schoolside_midterm.html',{'varuser':user['varuser'],
                        'company':user['company'],
                        'session':user['sessions'],
                        'replist':replist,
                        'term':term})


            else:
                return render(request,'reportsheet/halfterm.html',
                    {'varuser':user['varuser'],
                    'company':user['company'],
                    'session':user['sessions'],
                    'varerr':varerr})
        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')




    else:
        return HttpResponseRedirect('/login/')



def psd(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)

        if user['classteacher']:
            varerr =''
            getdetails =''
            return render(request,'reportsheet/psd.html',
                  {'varuser':user['varuser'],
                    'company':user['company'],
                    'session':user['sessions'],
                    'varerr':varerr})

        else:

            return HttpResponseRedirect('/reportsheet/access-denied/')

    else:
        return HttpResponseRedirect('/login/')

def getstudentlist(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,arm,term = acccode.split(':')
                getstu = Student.objects.filter(admitted_class = klass,admitted_arm=arm,admitted_session = session,gone = False).order_by('fullname')
                return render(request,'reportsheet/myclasslist.html',{'data':getstu,'term':term})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def stucourseform(request):
    if 'userid' in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method=='POST':
                varuser=request.session['userid']
                post=request.POST.copy()
                acccode=post['userid']
                adm,term=acccode.split(':')
                getstu=Student.objects.get(admissionno=adm,admitted_session=currse,gone=False)
                rec=StudentAcademicRecord.objects.get(student=getstu,term=term)
                sub=SubjectScore.objects.filter(academic_rec=rec)
                return render(request,'reportsheet/studentcf.html',{'getdetails':sub,'term':term})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



def studentcourseform(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        getstu = Student.objects.get(id=vid, admitted_session=currse,gone=False)
        teach= ClassTeacher.objects.get(teachername=varuser)
        form= cfform()
        if teach.klass==getstu.admitted_class:
            term = tblterm.objects.filter(status='ACTIVE')
            tr=[]
            for t in term:
                t=t.term
                tr.append(t)
            if StudentAcademicRecord.objects.filter(student = getstu):#,term = term):
               comm = StudentAcademicRecord.objects.filter(student = getstu)#,term = term)
               getdetails = SubjectScore.objects.filter(session = currse,klass = getstu.admitted_class, arm =getstu.admitted_arm,academic_rec = comm).order_by('num')
            return render(request,'reportsheet/subgroup.html',{'form':form,'term':tr,'session':currse,'varuser':varuser,'getdetails':getdetails,'stuid':getstu.id,'getstu':getstu})
        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')

    else:
        return HttpResponseRedirect('/login/')

def hgkvkuu(request,vid):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method=='POST':
                varuser = request.session['userid']
                varerr =""
                post=request.POST.copy()
                acccode= post['userid']
                vid,term=acccode.split(':')
                getstu = Student.objects.get(id=vid, admitted_session=currse)
                if StudentAcademicRecord.objects.filter(student = getstu,term = term):
                   comm = StudentAcademicRecord.objects.get(student = getstu,term = term)
                   getdetails = SubjectScore.objects.filter(session = currse,klass = getstu.admitted_class, arm = getsu.admitted_arm,term = term,academic_rec = comm).order_by('num')
                   return render(request,'reportsheet/studentcf.html',{'varuser':varuser,'data':getdetails,'stuid':getstu.id,'fullname':getstu.fullname})
        else:
            HttpResponseRedirect('/login/')
    else:
        return HttpResponseRedirect('/login/')

def pq(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        varerr='Past Questions'
        if request.method=='POST':
            form= mypqform(request.POST)
            if form.is_valid():
                session=form.cleaned_data['session']
                term=form.cleaned_data['term']
                subject= form.cleaned_data['subject']
                klass= form.cleaned_data['klass']
                if Student.objects.get(admitted_session=session,fullname=varuser,gone=False):
                    sett = tblquest.objects.filter(klass = klass,term = term, session=session,subject = subject)
                    questions=[]
                    for qst in sett:
                        sub=qst.subject
                        qst=str(qst.question)
                        qst=qst.split('/')[-1]
                        sett={'sub':sub,'qst':qst}
                        questions.append(sett)
                    return render(request,'reportsheet/pq.html',{'sett':questions,'varuser':varuser ,'varerr':varerr, 'session':session,'term':term,'klass':klass,'subject':subject})
        else:

            form= mypqform()
        return render(request,'reportsheet/stupq.html',{'form':form,'varuser':varuser,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')






def castudent(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method=='POST':
                varuser = request.session['userid']
                varerr =''
                getdetails =''
                post= request.POST.copy()
                acccode=post['userid']
                term,session,report = acccode.split(':')
                school=School.objects.get(id =1)

                date=datetime.date.today()


                try:
                    chk=tblresult.objects.get(session=session,reportsheet=report, term=term)
                except:
                    varerr= 'Date not set, contact the admin'
                    return render(request,'reportsheet/test.html',{'msg':varerr})

                chkdate = chk.deadline

                if date < chkdate:
                    msg = 'Results are being compiled, kindly check back on'
                    msg2 = chk.deadline
                    return render(request,'reportsheet/test.html',{'msg':msg,'msg1':msg2})




                stuinfo = Student.objects.get(admitted_session = session,fullname=varuser,gone = False)

                try:
                  codi = ClassTeacher.objects.get(klass=stuinfo.admitted_class,session=session,teachername='N/A')
                except:
                  codi = 'Not Entered'


                akrec = StudentAcademicRecord.objects.get(session=session, term =term,student=stuinfo)

                all_subjcts=SubjectScore.objects.filter(academic_rec=akrec,session=session, term=term)

                SUBJECT_COUNT= all_subjcts.count()

                if report == '----':
                    msg = 'select appropriate option'
                    return render(request,'reportsheet/ttest.html',{'msg':msg})


                elif report == 'Mid term':

                    msg = 'not Available'
                    return render(request,'reportsheet/test.html',{'msg':msg})

                    return render(request,'reportsheet/myassessajax.html',{'session':session,'varuser':varuser,'varerr':varerr,'replist':all_subjcts,'term':term})

                elif report == 'End term':

                    return render(request,'reportsheet/stuassess.html',{'session':session,
                        'studentinfo':stuinfo,
                        'varuser':varuser,
                        'pos':akrec.position,
                        'varerr':varerr,
                        'count':SUBJECT_COUNT,
                        'replist':all_subjcts,
                        'school':school,
                        'term':term})


        else:
            return HttpResponseRedirect('/welcome/')
    else:
        return HttpResponseRedirect('/login/')


def castudentrt(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method=='POST':
                varuser = request.session['userid']
                varerr =''
                getdetails =''
                post= request.POST.copy()
                acccode=post['userid']
                term,session,ca = acccode.split(':')
                school=School.objects.get(id =1)
                stuinfo = Student.objects.get(admitted_session = session,fullname=varuser,gone = False)

                try:
                  codi = ClassTeacher.objects.get(klass=stuinfo.admitted_class,session=session,teachername='N/A')
                except:
                  codi = 'Not Entered'

                if ca == '1st Ca':
                    replist = []
                    varbeg = stuinfo.admitted_class[0]
                    acaderec = StudentAcademicRecord.objects.get(student = stuinfo,term = term)
                    psycho = PsychomotorSkill.objects.get(academic_rec = acaderec)
                    subsco = SubjectScore.objects.filter(academic_rec = acaderec).order_by('num')
                    totsub = SubjectScore.objects.filter(academic_rec = acaderec).count()
                    msublist = []
                    for jj in subsco:
                        fca = jj.first_ca
                        totalperc1 = int(fca)/20
                        totalperc = totalperc1 * 100
                        if varbeg == 'S':
                            remark = seniorgrade(float(totalperc))
                        else:
                            remark = juniorgrade(float(totalperc))

                        msub = {'subject':jj.subject,'first_ca':fca,'totalperc':locale.format("%.1f",totalperc,grouping=True),'remark':remark['remark'],'grade':remark['grade'],'teacher':jj.subject_teacher}
                        msublist.append(msub)
                        #****************all i need in report******************************
                    jdic = {'date':date,'codi':codi,'studentinfo':stuinfo,'academic':acaderec,'pyscho':psycho,'subject':msublist}
                    replist.append(jdic)
                    return render(request,'reportsheet/myassessajax.html',{'session':session,'varuser':varuser,'varerr':varerr,'replist':replist,'school':school,'term':term})

                elif ca == '2nd Ca':
                    replist = []
                    varbeg = stuinfo.admitted_class[0]
                    acaderec = StudentAcademicRecord.objects.get(student = stuinfo,term = term)
                    psycho = PsychomotorSkill.objects.get(academic_rec = acaderec)
                    subsco = SubjectScore.objects.filter(academic_rec = acaderec).order_by('num')
                    totsub = SubjectScore.objects.filter(academic_rec = acaderec).count()
                    msublist = []
                    for jj in subsco:
                        sca = jj.second_ca
                        totalperc1 = int(sca)/20
                        totalperc = totalperc1 * 100
                        if varbeg == 'S':
                            remark = seniorgrade(float(totalperc))
                        else:
                            remark = juniorgrade(float(totalperc))

                        msub = {'subject':jj.subject,'second_ca':sca,'totalperc':locale.format("%.1f",totalperc,grouping=True),'remark':remark['remark'],'grade':remark['grade'],'teacher':jj.subject_teacher}
                        msublist.append(msub)
                        #****************all i need in report******************************
                    jdic = {'date':date,'codi':codi,'studentinfo':stuinfo,'academic':acaderec,'pyscho':psycho,'subject':msublist}
                    replist.append(jdic)

                    return render(request,'reportsheet/stuassess.html',{'session':session,'varuser':varuser,'varerr':varerr,'replist':replist,'school':school,'term':term})

                else:
                    return render(request,'index.html')
        else:
            return render(request,'index.html')
    else:
        return HttpResponseRedirect('/login/')


def mybills(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        form= studentform()
        return render(request,'reportsheet/mybills.html',{'form':form,'varuser':varuser})
    else:
        return HttpResponseRedirect('/login/')

def printmybill(request):
    if 'userid' in request.session:
        varuser = request.session['userid']
        varerr = ''
        getdetails = ''
        school = get_object_or_404(School, pk = 1)
        if request.method == 'POST':
            form = stuform(request.POST)
            if form.is_valid():
                session = form.cleaned_data['session']
                term = form.cleaned_data['term']
                bill_list = []
                # studata = Student.objects.filter(fullname =varuser, admitted_session = session, gone = False)
                studata = Student.objects.get(fullname =varuser, admitted_session = session, gone = False)
                varrid2 = 0
                getaddbill = ''
                billlist = []
                if tblbill.objects.filter(klass = studata.admitted_class, term = term, dayboarding = studata.dayboarding).count() == 0:
                    varrid = 0
                else:
                    getbill = tblbill.objects.filter(klass = studata.admitted_class, term = term, dayboarding = studata.dayboarding)
                    varrid1 = tblbill.objects.filter(klass = studata.admitted_class, term = term, dayboarding = studata.dayboarding).aggregate(Sum('billamount'))
                    varrid = varrid1['billamount__sum']
                    for j in getbill:
                        billdic = {
                            'desc': j.desc,
                            'billamount': locale.format('%.2f', j.billamount, grouping = True) }
                        billlist.append(billdic)

                if tbladditionalbill.objects.filter(session = session, admissionno = studata.admissionno, klass = studata.admitted_class, term = term).count() == 0:
                    varrid2 = 0
                    getaddbill = ''
                else:
                    getaddbill = tbladditionalbill.objects.filter(session = session, admissionno = studata.admissionno, klass = studata.admitted_class, term = term)
                    varrid11 = tbladditionalbill.objects.filter(session = session, admissionno = studata.admissionno, klass = studata.admitted_class, term = term).aggregate(Sum('billamount'))
                    varrid2 = varrid11['billamount__sum']
                    for h in getaddbill:
                        billdic = {
                            'desc': h.desc,
                            'billamount': locale.format('%.2f', h.billamount, grouping = True) }
                        billlist.append(billdic)

                varrid = varrid + varrid2
                billdic = {
                    'student': studata,
                    'bill': billlist,
                    'totalbill': locale.format('%.2f', varrid, grouping = True) }
                bill_list.append(billdic)


                return render(request,'reportsheet/billreport.html',{'varuser':varuser, 'varerr':varerr,'bill_list':bill_list,'school':school,'session':session,'term':term,'klass':studata.admitted_class})

        # return render(request,'bill/printbill.html',{'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')


def mystudykit(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        form= studentform()
        return render(request,'reportsheet/mystudykit.html',{'form':form,'varuser':varuser})
    else:
        return HttpResponseRedirect('/login/')

def mycomm(request):
    if 'userid' in request.session:
        varuser=request.session['userid']
        data=Student.objects.get(fullname=varuser,admitted_session=currse,gone=False)
        assignment=tblassignment.objects.filter(session=data.admitted_session,klass=data.admitted_class).order_by('submit_on','id')

        # form= studentform()
        return render(request,'assignment/assignment.html',{'data':assignment,'varuser':varuser})
    else:
        return HttpResponseRedirect('/login/')


def unautho(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =''
        return render(request,'reportsheet/unautorise.htm',{'varerr':varerr,'varuser':str(varuser).upper()})
    else:
        return HttpResponseRedirect('/login/')










def teacher_report(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        if subjectteacher.objects.filter(teachername = varuser).count() == 0 :
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        sec = ''
        pry = ''
        school=School.objects.get(id =1)
        for j in appused.objects.all():
            pry = j.primary
            sec = j.secondary
        if sec is True :
            pass
        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')
        if request.method == 'POST':
            form = caform(request.POST)
            if form.is_valid():
                session = form.cleaned_data['session']
                klass = form.cleaned_data['klass']
                term = form.cleaned_data['term']
                arm = form.cleaned_data['arm']
                subject = form.cleaned_data['subject']
                stu=Student.objects.filter(admitted_session=session,admitted_class=klass,admitted_arm=arm,gone=False)
                replist=[]
                for j in stu:
                        acadec= StudentAcademicRecord.objects.filter(student=j,term=term)
                        for recf in acadec:
                            rec=SubjectScore.objects.filter(academic_rec=recf,
                                subject=subject)
                            reca={'rec':rec,'stu':j}
                            replist.append(reca)
            return render(request,'reportsheet/scoresheet.html',{'varuser':varuser,'school':school,'session':session,'term':term, 'date':date,'form':form,'subject':subject,'class':klass,'replist':replist})
        else:
            form = caform()
        return render(request,'reportsheet/scoresheet.html',{'varuser':varuser,'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')








@csrf_exempt
def getarm(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,klass = acccode.split(':')
                kk = []
                sdic = {}
                data = tblsubjectteacher.objects.filter(teachername = varuser,status = 'ACTIVE',session = session,klass = klass).order_by('arm')
                for j in data:
                    j = j.room.stream.room
                    #print j
                    s = {j:j}
                    sdic.update(s)
                klist = sdic.values()

                for p in klist:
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

@csrf_exempt
def getmyterm(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                kk = []
                sdic = {}
                data = subjectteacher.objects.filter(teachername = varuser,status = 'ACTIVE',session = state).order_by('term')
                for j in data:
                    j = j.term
                    #print j
                    s = {j:j}
                    sdic.update(s)
                klist = sdic.values()
                klist.sort()
                for p in klist:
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







@csrf_exempt
def getsubjectlesson(request):
    if "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr = ""
                post = request.POST.copy()
                acccode = post['userid']
               # state = acccode
                session,klass = acccode.split(':')
                kk = []
                sdic = {}
                data = subjectteacher.objects.filter(teachername = varuser,session=session,klass = klass)
                for j in data:
                    j = j.subject
                    s = {j:j}
                    sdic.update(s)
                kk = sdic.values()
                sublists=kk
                #klist = sdic.values()
                #for p in klist:
                #    kk.append(p)
                return HttpResponse(json.dumps(kk),content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def getassign(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state=acccode
                session,klass,arm,term, subject= acccode.split(':')
                myassign=tblassignment.objects.filter(teacher=varuser,session=session,term=term,klass=klass,arm=arm,subject=subject)
                return HttpResponse(json.dumps(kk), content_type='application/json')
                # return render(request,'assignment/tview.html',{'data':myassign})

    else:
        return HttpResponseRedirect('/login/')



def editca(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.staffname
        sec = ''
        pry = ''
        for j in appused.objects.all():
            pry = j.primary
            sec = j.secondary
        if sec is True :
            pass
        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails = SubjectScore.objects.get(id = vid)
        admno1 = getdetails.academic_rec.student.admissionno
        klass1 = getdetails.klass
        arm1 = getdetails.arm
        subject1 = getdetails.subject
        session1 = getdetails.session
        term1 = getdetails.term
        if request.method == 'POST':
             ca1 = request.POST['firstca']
             ca2 = request.POST['secondca']
             ca3 = request.POST['thirdca']
             ca4 = request.POST['fourthca']
             exam = request.POST['exam']
             if exam == "":
                 exam = 0
             if ca1 == "":
                 ca1 = 0
             if ca2 == "":
                 ca2 = 0
             if ca3 == "":
                 ca3 = 0
             if ca4 == "":
                 ca4 = 0
             try:
                h = int(exam)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h1 = int(ca1)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h2 = int(ca2)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h3 = int(ca3)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h4 = int(ca4)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             if klass1 =='SS 3' and term1 =='Second':
                 h1 = 0
                 h2 = 0
                 h3 = 0
             elif klass1 =='JS 3' and term1 =='Second':
                 h1 = 0
                 h2 = 0
                 h3 = 0
             else:
                 if h > 70 :
                     h = 0
                 if h1 > 10 :
                     h1 = 0
                 if h2 > 10 :
                     h2 = 0
                 if h3 > 10 :
                     h3 = 0
                 if h4 > 10 :
                     h4 = 0
             getdetails.first_ca = h1
             getdetails.second_ca = h2
             getdetails.third_ca = h3
             getdetails.fourth_ca = h4
        #     getdetails.sixth_ca = h3
        #     getdetails.fifth_ca = h1+h2
             getdetails.exam_score = h
             getdetails.save()
             #**********************getting the class average
             getdetails2 = SubjectScore.objects.get(id = vid)
             admno = getdetails2.academic_rec.student.admissionno
             klass = getdetails2.klass
             arm = getdetails2.arm
             subject = getdetails2.subject
             session = getdetails2.session
             term = getdetails2.term
             fullname = getdetails2.academic_rec.student.fullname

             #************TOTTAL STUDENT IN CLASS offering subject************
             totstudent = SubjectScore.objects.filter(session = session,term = term,klass = klass,arm = arm,subject = subject).count()
             #********************term score total****************
             totsubject = SubjectScore.objects.filter(session = session,term = term,klass = klass,arm = arm,subject = subject).aggregate(Sum('end_term_score'))

             varrid = totsubject['end_term_score__sum']
             subavg = varrid/totstudent
             annavg = 0
             if term == 'Third':
                 an = annualaverage(str(admno),str(session),str(arm),str(klass),str(subject))
             SubjectScore.objects.filter(klass = klass,arm = arm,subject = subject,session = session,term = term).update(subject_teacher = uenter.upper(),subject_avg = subavg)
             #***************************getting subject position**************************#
             sp = subjectposition(str(session),str(subject),str(term),str(klass),str(arm))
             #*****************************calculate percentage
             tn = percent(str(session),str(klass),str(arm),str(admno),str(term))
             #***********************getting the class position
             cp = classposition(str(session),str(term),str(klass),str(arm))
             #************getting stream position****************
             cp1 = classposition1(str(session),str(term),str(klass))
             c = klass[0] #if the first alphabet of thee selected class is P FOR PRIMMARY, Y FOR YEAR, B FOR BASIC , N FOR NURSERY C FOR CLASS, L FOR LOWER PRIMARY
             if c.upper() =='P' or c.upper() == 'Y' or c.upper() == 'B' or c.upper() == 'N' or c.upper() == 'C' or c.upper() == 'L':
                 return HttpResponseRedirect('/reportsheet/primary_assessment/%s/%s/%s/%s/%s/'%(str(session).replace('/','j'),str(klass).replace(' ','k'),str(arm).replace(' ','k'),str(fullname).replace(' ','z'),str(term).replace(' ','0')))
             else:  #for JSS AND SSS
                 #return HttpResponseRedirect('/reportsheet/enterca/')
                 return HttpResponseRedirect('/reportsheet/secondary_assessment/%s/%s/%s/%s/%s/'%(str(session).replace('/','j'),str(klass).replace(' ','k'),str(arm).replace(' ','k'),str(subject).replace(' ','z'),str(term).replace(' ','0')))
        else:
            form = caform()
            return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')



def editcas(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.staffname
        sec = ''
        pry = ''
        for j in appused.objects.all():
            pry = j.primary
            sec = j.secondary
        if sec is True :
            pass
        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails = SubjectScore.objects.get(id = vid)
        admno1 = getdetails.academic_rec.student.admissionno
        klass1 = getdetails.klass
        arm1 = getdetails.arm
        subject1 = getdetails.subject
        session1 = getdetails.session
        term1 = getdetails.term

        if request.method == 'POST':
             ca4 = request.POST['fourthca']
             ca5 = request.POST['fifthca']
             ca6 = request.POST['sixthca']
             rep = request.POST['report']


             if ca4 == "":
                 ca4 = 0
             if ca5 == "":
                 ca5 = 0
             if ca6 == "":
                 ca6 = 0

             h4 = int(ca4)
             h5 = int(ca5)
             h6 = int(ca6)


             if h4 > 20 :
                 h4 = 0
             if h5 > 20 :
                 h5 = 0
             if h6 > 60 :
                 h6 = 0

             getdetails.fourth_ca = h4
             getdetails.fifth_ca = h5
             getdetails.sixth_ca = h6

             getdetails.save()

             #**********************getting the classroom average*********************
             getdetails2 = SubjectScore.objects.get(id = vid)
             admno = getdetails2.academic_rec.student.admissionno
             klass = getdetails2.klass
             arm = getdetails2.arm
             grp=getdetails2.subject_group
             subject = getdetails2.subject
             session = getdetails2.session
             term = getdetails2.term
             fullname = getdetails2.academic_rec.student.fullname


             #************TOTAL STUDENT IN CLASS offering subject************
             totstudent = SubjectScore.objects.filter(session = session,term = term,klass = klass,arm = arm,subject = subject).count()


             #********************endterm score total****************
             totsubject = SubjectScore.objects.filter(session = session,term = term,klass = klass,arm = arm,subject = subject).aggregate(Sum('end_term_score'))
             varrid = totsubject['end_term_score__sum']

             subavg = varrid/totstudent

             SubjectScore.objects.filter(klass = klass,arm = arm,subject = subject,session = session,term = term).update(subject_teacher = uenter.upper(),subject_avg = subavg)

             annavg = 0
             if term == 'Third':
                 an = annualaverage(str(admno),str(session),str(arm),str(klass),str(subject))



             #***************************getting subject position**************************#
             sp = subjectposition(str(session),str(subject),str(term),str(klass),str(arm))


             #*****************************calculate percentage
             # tn = percent(str(session),str(klass),str(arm),str(admno),str(term))


             #******************getting mid term classroom average*****************
             ca=classaverageEnd(klass,session,term,arm)

             sa=studentaverageEnd(admno,term,session,klass,arm)


             #***********************getting the classroom position*******
             cp = classposition(str(session),str(term),str(klass),str(arm))


             #************getting class position****************
             cp1 = classposition1(str(session),str(term),str(klass))
             c = klass[0]

             return HttpResponseRedirect('/reportsheet/secondary_assessment/%s/%s/%s/%s/%s/%s/%s/'%(str(session).replace('/','j'),str(klass).replace(' ','k'),str(arm).replace(' ','k'),str(subject).replace(' ','k'),str(term).replace(' ','0'),str(grp).replace(' ','m'),str(rep).replace(' ','p')))


        else:
            form = caform()
            return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')


def editcas_ori(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.staffname
        sec = ''
        pry = ''
        for j in appused.objects.all():
            pry = j.primary
            sec = j.secondary
        if sec is True :
            pass
        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails = SubjectScore.objects.get(id = vid)
        admno1 = getdetails.academic_rec.student.admissionno
        klass1 = getdetails.klass
        arm1 = getdetails.arm
        subject1 = getdetails.subject
        session1 = getdetails.session
        term1 = getdetails.term

        if request.method == 'POST':
             ca4 = request.POST['fourthca']
             ca5 = request.POST['fifthca']
             ca6 = request.POST['sixthca']
             rep = request.POST['report']

             if ca4 == "":
                 ca4 = 0
             if ca5 == "":
                 ca5 = 0
             if ca6 == "":
                 ca6 = 0



             h4 = int(ca4)
             h5 = int(ca5)
             h6 = int(ca6)

             if klass1 =='SS 3' and term1 =='Second':
                 h1 = 0
                 h2 = 0
             elif klass1 =='JS 3' and term1 =='Second':
                 h1 = 0
                 h2 = 0
             else:

                 if h4 > 20 :
                     h4 = 0
                 if h5 > 20 :
                     h5 = 0
                 if h6 > 60 :
                     h6 = 0

             getdetails.fourth_ca = h4
             getdetails.fifth_ca = h5
             getdetails.sixth_ca = h6
             getdetails.save()

             #**********************getting the classroom average*********************
             getdetails2 = SubjectScore.objects.get(id = vid)
             admno = getdetails2.academic_rec.student.admissionno
             klass = getdetails2.klass
             arm = getdetails2.arm
             grp=getdetails2.subject_group
             subject = getdetails2.subject
             session = getdetails2.session
             term = getdetails2.term
             fullname = getdetails2.academic_rec.student.fullname


             #************TOTAL STUDENT IN CLASS offering subject************
             totstudent = SubjectScore.objects.filter(session = session,term = term,klass = klass,arm = arm,subject = subject).count()


             #********************term score total****************
             totsubject = SubjectScore.objects.filter(session = session,term = term,klass = klass,arm = arm,subject = subject).aggregate(Sum('end_term_score'))
             varrid = totsubject['end_term_score__sum']
             subavg = varrid/totstudent
             SubjectScore.objects.filter(klass = klass,arm = arm,subject = subject,session = session,term = term).update(subject_teacher = uenter.upper(),subject_avg = subavg)

             annavg = 0
             if term == 'Third':
                 an = annualaverage(str(admno),str(session),str(arm),str(klass),str(subject))



             #***************************getting subject position**************************#
             sp = subjectposition(str(session),str(subject),str(term),str(klass),str(arm))


             #*****************************calculate percentage
             # tn = percent(str(session),str(klass),str(arm),str(admno),str(term))


             #******************getting mid term classroom average*****************
             ca=classaverageEnd(klass,session,term,arm)

             sa=studentaverageEnd(admno,term,session,klass,arm)



             #***********************getting the classroom position*******
             cp = classposition(str(session),str(term),str(klass),str(arm))


             #************getting class position****************
             cp1 = classposition1(str(session),str(term),str(klass))
             c = klass[0]

             return HttpResponseRedirect('/reportsheet/secondary_assessment/%s/%s/%s/%s/%s/%s/%s/'%(str(session).replace('/','j'),str(klass).replace(' ','k'),str(arm).replace(' ','k'),str(subject).replace(' ','k'),str(term).replace(' ','0'),str(grp).replace(' ','m'),str(rep).replace(' ','p')))

        else:
            form = caform()
            return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')



def editcas2(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.staffname
        sec = ''
        pry = ''
        for j in appused.objects.all():
            pry = j.primary
            sec = j.secondary

        if sec is False :
            return HttpResponseRedirect('/reportsheet/access-denied/')


        varerr =''
        getdetails = SubjectScore.objects.get(id = vid)
        admno1 = getdetails.academic_rec.student.admissionno
        klass1 = getdetails.klass
        arm1 = getdetails.arm
        subject1 = getdetails.subject
        session1 = getdetails.session
        term1 = getdetails.term
        grp=getdetails.subject_group

        if request.method == 'POST':
             ca1 = request.POST['firstca']
             ca2 = request.POST['secondca']
             ca3 = request.POST['thirdca']
             rep = request.POST['report']

             if ca1 == "":
                 ca1 = 0
             if ca2 == "":
                 ca2 = 0
             if ca3 == "":
                 ca3 = 0

             h1= int(ca1)
             h2 = int(ca2)
             h3 = int(ca3)


             if klass1 =='SS 3' and term1 =='Second':
                 h1 = 0
                 h2 = 0
             elif klass1 =='JS 3' and term1 =='Second':
                 h1 = 0
                 h2 = 0
             else:
                 if h1 > 10 :
                     h1 = 0
                 if h2 > 10 :
                     h2 = 0
                 if h3> 20 :
                     h3 = 0

             getdetails.first_ca = h1
             getdetails.second_ca = h2
             getdetails.third_ca = h3

             getdetails.save()

             # I WISH THE CODE ENDS HERE, SO TECHERS SPEND JUST SECONDS ENTERING SCORES

    #s**********************midterm Student average*********************
            # if subject1 == 'MATHEMATICS' :
             sa=studentaveragemid(admno1,term1,session1,klass1,arm1) #student stat

             sub=subjectaveragemid(term1,session1,klass1,arm1,subject1) #class stat

          ##*****************midterm classroom average *************************
             ca=classaveragemid(klass1,session1,term1,arm1)#class stat

             return HttpResponseRedirect('/reportsheet/secondary_assessment/%s/%s/%s/%s/%s/%s/%s/'%(str(session1).replace('/','j'),str(klass1).replace(' ','k'),str(arm1).replace(' ','k'),str(subject1).replace(' ','k'),str(term1).replace(' ','0'),str(grp).replace(' ','m'),str(rep).replace(' ','p')))


        else:
            form = caform()
            return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')




def editcapry(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.staffname
        sec = ''
        pry = ''
        for j in appused.objects.all():
            pry = j.primary
            sec = j.secondary
        if pry is True :
            pass
        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails = SubjectScore.objects.get(id = vid)
        admno1 = getdetails.academic_rec.student.admissionno
        klass1 = getdetails.klass
        arm1 = getdetails.arm
        subject1 = getdetails.subject
        session1 = getdetails.session
        term1 = getdetails.term
        if request.method == 'POST':
             ca1 = request.POST['firstca']
             ca2 = request.POST['secondca']
             ca3 = request.POST['thirdca']
             exam = request.POST['exam']
             if exam == "":
                 exam = 0
             if ca1 == "":
                 ca1 = 0
             if ca2 == "":
                 ca2 = 0
             if ca3 == "":
                 ca3 = 0
             try:
                h = int(exam)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h1 = int(ca1)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h2 = int(ca2)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h3 = int(ca3)
             except :
                 return HttpRsponseRedirect('/reportsheet/enterca/')
             if klass1 =='SS 3' and term1 =='Second':
                 h1 = 0
                 h2 = 0
                 h3 = 0
             elif klass1 =='JS 3' and term1 =='Second':
                 h1 = 0
                 h2 = 0
                 h3 = 0
             else:
                 if h > 70 :
                     h = 0
                 if h1 > 10 :
                     h1 = 0
                 if h2 > 10 :
                     h2 = 0
                 if h3 > 10 :
                     h3 = 0
             getdetails.first_ca = h1
             getdetails.second_ca = h2
             getdetails.third_ca = h3
             getdetails.sixth_ca = h3
             getdetails.fifth_ca = h1+h2
             getdetails.exam_score = h
             getdetails.save()
             #**********************getting the class average
             getdetails2 = SubjectScore.objects.get(id = vid)
             admno = getdetails2.academic_rec.student.admissionno
             klass = getdetails2.klass
             arm = getdetails2.arm
             subject = getdetails2.subject
             session = getdetails2.session
             term = getdetails2.term
             fullname = getdetails2.academic_rec.student.fullname
             #************TOTTAL STUDENT IN CLASS offering subject************
             totstudent = SubjectScore.objects.filter(session = session,term = term,klass = klass,arm = arm,subject = subject).count()
             #********************term score total****************
             totsubject = SubjectScore.objects.filter(session = session,term = term,klass = klass,arm = arm,subject = subject).aggregate(Sum('end_term_score'))
             varrid = totsubject['end_term_score__sum']
             subavg = varrid/totstudent
             annavg = 0
             if term == 'Third':
                 an = annualaverage(str(admno),str(session),str(arm),str(klass),str(subject))
             SubjectScore.objects.filter(klass = klass,arm = arm,subject = subject,session = session,term = term).update(subject_teacher = uenter.upper(),subject_avg = subavg)
             #***************************getting subject position**************************#
             sp = subjectposition(str(session),str(subject),str(term),str(klass),str(arm))
             #*****************************calculate percentage
             tn = percent(str(session),str(klass),str(arm),str(admno),str(term))
             #***********************getting the class position
             cp = classposition(str(session),str(term),str(klass),str(arm))
             #************getting stream position****************
             cp1 = classposition1(str(session),str(term),str(klass))
             c = klass[0] #if the first alphabet of thee selected class is P FOR PRIMMARY, Y FOR YEAR, B FOR BASIC , N FOR NURSERY C FOR CLASS, L FOR LOWER PRIMARY
             if c.upper() =='P' or c.upper() == 'Y' or c.upper() == 'B' or c.upper() == 'N' or c.upper() == 'C' or c.upper() == 'L':
                 return HttpResponseRedirect('/reportsheet/primary_assessment/%s/%s/%s/%s/%s/'%(str(session).replace('/','j'),str(klass).replace(' ','k'),str(arm).replace(' ','k'),str(fullname).replace(' ','z'),str(term).replace(' ','0')))
             else:  #for JSS AND SSS
                 #return HttpResponseRedirect('/reportsheet/enterca/')
                 return HttpResponseRedirect('/reportsheet/secondary_assessment/%s/%s/%s/%s/%s/'%(str(session).replace('/','j'),str(klass).replace(' ','k'),str(arm).replace(' ','k'),str(subject).replace(' ','z'),str(term).replace(' ','0')))
        else:
            form = caform()
            return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')


"""
def editca(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.staffname
        sec = ''
        pry = ''
        for j in appused.objects.all():
            pry = j.primary
            sec = j.secondary
        #if pry is True :
        #    pass
        #else:
        #    return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails = SubjectScore.objects.get(id = vid)
        if request.method == 'POST':
             ca1 = request.POST['firstca']
             ca2 = request.POST['secondca']
             ca3 = request.POST['thirdca']
             exam = request.POST['exam']
             if exam == "":
                 exam = 0
             if ca1 == "":
                 ca1 = 0
             if ca2 == "":
                 ca2 = 0
             if ca3 == "":
                 ca3 = 0
             try:
                h = float(exam)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h1 = float(ca1)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h2 = float(ca2)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             try:
                 h3 = float(ca3)
             except :
                 return HttpResponseRedirect('/reportsheet/enterca/')
             if h > 70 :
                 h = 70
             if h1 > 10 :
                 h1 = 10
             if h2 > 10 :
                 h2 = 10
             if h3 > 10 :
                 h3 = 10
             getdetails.first_ca = str(h1)
             getdetails.second_ca = str(h2)
             getdetails.third_ca = str(h3)
             getdetails.exam_score = str(h)
             getdetails.fifth_ca = str(h2)+str(h1)
             getdetails.save()
             #**********************getting the class average
             getdetails2 = SubjectScore.objects.get(id = vid)
             admno = getdetails2.academic_rec.student.admissionno
             klass = getdetails2.klass
             arm = getdetails2.arm
             subject = getdetails2.subject
             session = getdetails2.session
             term = getdetails2.term
             fullname = getdetails2.academic_rec.student.fullname
             totstudent = SubjectScore.objects.filter(klass = klass,arm = arm,subject = subject,session = session,term = term).count()
             totsubject = SubjectScore.objects.filter(klass = klass,arm = arm,subject = subject,session = session,term = term).aggregate(Sum('end_term_score'))
             varrid = totsubject['end_term_score__sum']
             subavg = varrid/totstudent
             annavg = 0
             ns1 = str(subject).replace(' ','z')
             ns = str(ns1).replace('$','q')
             if term == 'Third':
                 an = annualaverage(str(admno),str(session),str(arm),str(klass),str(subject))
                 #print 'Annual Average :',an
             SubjectScore.objects.filter(klass = klass,arm = arm,subject = subject,session = session,term = term).update(subject_teacher = uenter.upper(),subject_avg = subavg)

             #*************************************************************************getting subject position
             sp = subjectposition(str(session),str(subject),str(term),str(klass),str(arm))
             #*****************************calculate percentage
             tn = percent(str(session),str(klass),str(arm),str(admno),str(term))
             #***********************getting the class position
             cp = classposition(str(session),str(term),str(klass),str(arm))
             c = klass[0]
             if c.upper() =='P' or c.upper() == 'Y' or c.upper() == 'B' or c.upper() == 'N' or c.upper() == 'C' or c.upper() == 'L':
                #here i redirect to primary page
                 #return primary_url(str(session),str(klass),str(arm),str(fullname),str(term))
                 fname1 = str(fullname).replace(' ','z')
                 fname2 = fname1.replace('-','i')
                 fname  = fname2.replace("'",'u')
                 return HttpResponseRedirect('/reportsheet/primary_assessment/%s/%s/%s/%s/%s/'%(str(session).replace('/','j'),str(klass).replace(' ','k'),str(arm).replace(' ','k'),fname,str(term).replace(' ','0')))
             else:
                 #return HttpResponseRedirect('/reportsheet/enterca/')
                 return HttpResponseRedirect('/reportsheet/secondary_assessment/%s/%s/%s/%s/%s/'%(str(session).replace('/','j'),str(klass).replace(' ','k'),str(arm).replace(' ','k'),ns,str(term).replace(' ','0')))
        else:
            form = caform()
            return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')
"""

def getsubjectscore(request):
        if  "userid" in request.session:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                if request.method == 'POST':
                    varuser = request.session['userid']
                    varerr =""
                    post = request.POST.copy()
                    acccode = post['userid']
                    getdetails = SubjectScore.objects.get(id = acccode)
                    return render(request,'reportsheet/editca.html',{'getdetails':getdetails})
                else:
                    gdata = ""
                    return render(request,'index.html',{'gdata':gdata})
            else:

                gdata = ""
                return render(request,'getlg.htm',{'gdata':gdata})
        else:
            return HttpResponseRedirect('/login/')



def getsubjectscore2(request):
        if  "userid" in request.session:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                if request.method == 'POST':
                    varuser = request.session['userid']
                    varerr =""
                    post = request.POST.copy()
                    acccode = post['userid']

                    # svid,reporttype= acccode.split(':')
                    getdetails = SubjectScore.objects.get(id = acccode)
                    return render(request,'reportsheet/editca1.html',{'getdetails':getdetails,'ak':acccode})
                else:
                    gdata = ""
                    return render(request,'index.html',{'gdata':gdata})
            else:

                gdata = ""
                return render(request,'getlg.htm',{'gdata':gdata})
        else:
            return HttpResponseRedirect('/login/')

def getsubjectscorep(request):
        if  "userid" in request.session:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                if request.method == 'POST':
                    varuser = request.session['userid']
                    varerr =""
                    post = request.POST.copy()
                    acccode = post['userid']
                    getdetails = SubjectScore.objects.get(id = acccode)
                    return render(request,'reportsheet/editcap.html',{'getdetails':getdetails})
                else:
                    gdata = ""
                    return render(request,'index.html',{'gdata':gdata})
            else:

                gdata = ""
                return render(request,'getlg.htm',{'gdata':gdata})
        else:
            return HttpResponseRedirect('/login/')




def getcomm(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        if ClassTeacher.objects.filter(teachername = varuser).count() == 0 :
            return HttpResponseRedirect('/reportsheet/access-denied/')
        user = tbluserprofile.objects.get(username = varuser)
        varerr =''
        getdetails =''
        form = caform()
        return render(request,'reportsheet/comm.html',{'varuser':varuser,'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getstudentaff(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,arm,term = acccode.split(':')
                data=[]

                bstream = tblbusinessstream.objects.get(branch= user['branch'], stream_alias = klass)
                streamroom = tblbusinessstreamrooms.objects.get(branch=user['branch'],stream=bstream,room = arm)


                getstu = tblStudentAcademicRecord.objects.filter(branch= user['branch'], admitted_session = session,
                    term = term, admitted_class = klass,  admitted_arm = arm ,gone = False )

                if getstu.count() == 0:
                    msg = 'No students found'
                    return render(request,'reportsheet/selectloan.html',{'msg':msg})
                else:
                    for k in getstu:
                        ccc = tblsubjectScores.objects.filter(branch=user['branch'],
                            academic_rec = k, classroom = streamroom)

                        affec = AffectiveSkill.objects.get(branch=user['branch'],academic_rec = k)
                        if affec.status == True:
                            checkaff='Checked'
                        else:
                            checkaff='Unchecked'

                        psyco = PsychomotorSkill.objects.get(branch=user['branch'],academic_rec = k)

                        if psyco.status == True:
                            checkpsy='Checked'
                        else:
                            checkpsy='Unchecked'

                        stdic = {'studentinfo':k,'affective':affec,'psyco':psyco,'checkaff':checkaff,'checkpsy':checkpsy}
                        data.append(stdic)

                    return render(request,'reportsheet/affec.html',{'klass':klass,
                        'data':data,'session':session,'term':term,'arm':arm})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getaffective(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)

                post = request.POST.copy()
                acccode = post['userid']

                acccode = post['userid']
                vid,klass = acccode.split(':')

                stlist=[]


                bsec = getbusiness_section(user['branch'],klass)
                dent = tblde.objects.get(branch=user['branch'],section=bsec['bsec'])

                if dent.status == 1:

                    getdetails = AffectiveSkill.objects.get(id = vid)
                    aff=getdetails.affective_data

                    context={'affective_data':aff ,'getdetails':getdetails}



                    return render(request,'reportsheet/editaff.html',context)
                else:
                    return render(request,'reportsheet/noedit.html')

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')




def editaffective(request,vid):
    if 'userid' in request.session:
        affective = get_object_or_404(AffectiveSkill, pk=vid)
        affective_data = affective.affective_data or {}

        if request.method == 'POST':
            new_data = {}
            for key in affective_data.keys():
                selected = request.POST.get(key)
                new_data[key] = int(selected) if selected else affective_data[key]
            affective.affective_data = new_data
            affective.status=True
            affective.save()

        return HttpResponseRedirect('/reportsheet/psd/')

    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getpsyco(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                vid,klass = acccode.split(':')


                bsec = getbusiness_section(user['branch'],klass)
                dent = tblde.objects.get(branch=user['branch'],section=bsec['bsec'])

                if dent.status == 1:

                    getdetails = PsychomotorSkill.objects.get(id = vid)

                    psy=getdetails.psycho_data

                    context={'getdetails':getdetails}


                    return render(request,'reportsheet/editpsyco.html',context)

                else:
                    return render(request,'reportsheet/noedit.html')

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')




def editpsyco(request,vid):
    if 'userid' in request.session:
        psy = get_object_or_404(PsychomotorSkill, pk=vid)
        psy_data = psy.psycho_data or {}
        if request.method == 'POST':
            new_data = {}
            for key in psy_data.keys():
                selected = request.POST.get(key)
                new_data[key] = int(selected) if selected else psy_data[key]
            psy.psycho_data = new_data
            psy.status=True
            psy.save()


        return HttpResponseRedirect('/reportsheet/psd/' )

    else:
        return HttpResponseRedirect('/login/')




def comment(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,arm,term = acccode.split(':')
                #print klass
                data = []
                getstu = Student.objects.filter(admitted_class = klass,admitted_arm=arm,admitted_session = session,gone = False).order_by('-sex','fullname')
                for p in getstu:
                    if StudentAcademicRecord.objects.filter(student = p,term = term):
                        comm = StudentAcademicRecord.objects.get(student = p,term = term)
                        affec = AffectiveSkill.objects.get(academic_rec = comm)
                        psyco = PsychomotorSkill.objects.get(academic_rec = comm)
                        stdic = {'studentinfo':p,'comment':comm,'affective':affec,'psyco':psyco}
                        data.append(stdic)
                return render(request,'reportsheet/comment.html',{'data':data})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')




def getaffective2(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.expensedecription
        varerr =''
        getdetails = SubjectScore.objects.get(id = vid)
        if request.method == 'POST':
            ca1 = request.POST['firstca']
            ca2 = request.POST['secondca']
            exam = request.POST['exam']
            if exam == "":
                exam = 0
            if ca1 == "":
                ca1 = 0
            if ca2 == "":
                ca2 = 0
            try:
                h = int(exam)
            except :
                return HttpResponseRedirect('/reportsheet/enterca/')
            try:
                h1 = int(ca1)
            except :
                return HttpResponseRedirect('/reportsheet/enterca/')
            try:
                h2 = int(ca2)
            except :
                return HttpResponseRedirect('/reportsheet/enterca/')
            if h > 60 :
                h = 60
            if h1 > 20 :
                h1 = 20
            if h2 > 20 :
                h2 = 20
            getdetails.first_ca = h1
            getdetails.second_ca = h2
            getdetails.exam_score = h
            getdetails.save()
            return HttpResponseRedirect('/reportsheet/enterca/')
        else:
            form = caform()

        return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')




def getcomment(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails = StudentAcademicRecord.objects.get(id = acccode)
                student = getdetails.student.id


                dent = tblde.objects.get(id=1)
                if dent.status == 1:

                    if getdetails.term == 'First':
                        term=   'Second'
                        pt='First'

                    elif getdetails.term=='Second':
                        term = 'Third'
                        pt='Second'

                    elif getdetails.term=='Third':
                        term = 'First'
                        pt='Third'

                    # getdetails = StudentAcademicRecord.objects.get(student = student, term = term) #next term
                    getdetails2 = StudentAcademicRecord.objects.get(student = student, term = pt) #current term
                    getdetails = tblterm.objects.get(term =term)
                    return render(request,'reportsheet/editcomment.html',{
                        'current_term':getdetails2,
                        'next_term':getdetails})
                else:
                    return render(request,'reportsheet/noedit.html')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

def editcomment_old(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =''
        getdetails = ''
        if request.method == 'POST':
            comments = request.POST['class_teacher_comment']
            noopen = request.POST['noopen']
            nopresent = request.POST['nopresent']
            nexttem = request.POST['nexttem']
            tday = ''
            if nexttem == "":
                tday = datetime.date.today()
            else:
                rday,rmonth,ryear = nexttem.split('-')
                tday = int(ryear),int(rmonth),int(rday)
            if comments == "" or nopresent == "" or noopen == "" :
                return HttpResponseRedirect('/reportsheet/comment/')
            try:
                j = int(noopen)
            except :
                j = 0
            try:
                k = int(nopresent)
            except :
                k = 0
            l = j - k
            getdetails = StudentAcademicRecord.objects.get(id = vid)
            session = getdetails.session
            term = getdetails.term
            getdetails.class_teacher_comment = comments
            getdetails.days_open = j
            getdetails.days_present = k
            getdetails.days_absent = l
            getdetails.next_term_start=tday
            getdetails.save()
            StudentAcademicRecord.objects.filter(session = session,term = term).update(next_term_start = tday)

            return HttpResponseRedirect('/reportsheet/ca_comments/')
        else:
            form = caform()
        return render(request,'reportsheet/editca.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')



def editcommentca2(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =''
        getdetails = ''
        if request.method == 'POST':
            comments = request.POST['comment']
            getdetails = StudentAcademicRecord.objects.filter(id = vid).update(com2=comments)
            return HttpResponseRedirect('/reportsheet/ca_comments/')
    else:
        return HttpResponseRedirect('/login/')







def addsubject(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)

        if user['classteacher']:

            varerr =''
            getdetails =''

            return render(request,'reportsheet/addsubject.html',
                {'varuser':user['varuser'],
                'company':user['company'],
                'session':user['sessions'],
                'varerr':varerr})

        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getsubject4student(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user= ratifyuser(varuser)

                post = request.POST.copy()
                acccode = post['userid']
                session,klass,arm,term,student = acccode.split(':')

                # return render(request,'sysadmin/selectloan.html',{'msg':student})

                bstream = tblbusinessstream.objects.get(branch= user['branch'], stream_alias = klass)
                streamroom = tblbusinessstreamrooms.objects.get(branch=user['branch'],stream=bstream,room = arm)

                stu= tblstudents.objects.get(admissionno=student)

                getstu = tblStudentAcademicRecord.objects.filter(branch= user['branch'], admitted_session = session,
                    term = term, student=stu)

                if getstu.count() == 0:
                    msg = 'No students found'
                    return render(request,'sysadmin/selectloan.html',{'msg':msg})
                else:
                    k=getstu.get()
                    ccc = tblsubjectScores.objects.filter(branch=user['branch'],academic_rec = k,
                        classroom = streamroom)

                    if ccc.count() == 0:
                        msg = 'No Subjects found'
                        return render(request,'sysadmin/selectloan.html',{'msg':msg})

                    else:

                        return render(request,'reportsheet/subject.html',
                            {'getdetails':ccc,'getstu':k})

            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



def addstudentsubject(request):
    if  "userid" in request.session:
        varuser = request.session['userid']

        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.expensedecription


        if ClassTeacher.objects.filter(teachername = varuser).count() == 0 :
            return HttpResponseRedirect('/reportsheet/access-denied/')

        varerr =''
        getdetails =''
        if request.method == 'POST':
            form = addsubjectform(request.POST) # A form bound to the POST data
            if form.is_valid():
                expenses = form.cleaned_data['expenses']
                return HttpResponseRedirect('/bill/expensesname/')
        else:
            form = addsubjectform()
        return render(request,'reportsheet/addsubject.html',{'varuser':varuser,'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')

def getstudentsubject(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,arm,term = acccode.split(':')
                kk = []

                if term =='First':
                    data = Student.objects.filter(admitted_session = session,admitted_class = klass,first_term=True,admitted_arm = arm,gone = False).order_by('fullname')
                elif term == 'Second':
                    data = Student.objects.filter(admitted_session = session,admitted_class = klass,second_term=True,admitted_arm = arm,gone = False).order_by('fullname')

                elif term=='Third':
                    data = Student.objects.filter(admitted_session = session,admitted_class = klass,third_term=True,admitted_arm = arm,gone = False).order_by('fullname')

                for p in data:
                    kk.append(p.fullname)
                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:

            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')



# def addmoresubject(request):
#     if  "userid" in request.session:
#         varuser = request.session['userid']
#         user = tbluserprofile.objects.get(username = varuser)
#         uenter = user.expensedecription
#         varerr =''
#         getdetails =''
#         term_l = ['First','Second','Third']
#         if request.method == 'POST':
#             admno = request.POST['admno']
#             session = request.POST['session']
#             term1 = request.POST['term']
#             subclass = request.POST['subclass']
#             subjectlist = request.POST['subjectlist']
#             stuacarec = Student.objects.get(admissionno = admno,admitted_session = session)
#             for term in term_l:
#                 if StudentAcademicRecord.objects.filter(student = stuacarec,term = term):
#                     pass
#                 else:
#                     academic_record = StudentAcademicRecord(student=stuacarec, klass=stuacarec.admitted_class,arm=stuacarec.admitted_arm, term=term, session=stuacarec.admitted_session)
#                     academic_record.save()
#                     aff =  AffectiveSkill(academic_rec=academic_record)
#                     aff.save()
#                     psyco = PsychomotorSkill(academic_rec=academic_record)
#                     psyco.save()

#             gets = Subject.objects.filter(subject = subjectlist)
#             num = 1
#             for p in gets:
#                num = p.num
#             if term1 == 'First':
#                 for term in term_l:
#                     stuac = StudentAcademicRecord.objects.get(student = stuacarec,term = term)
#                     if SubjectScore.objects.filter(academic_rec = stuac,term = term,subject = subjectlist).count() == 0:
#                        SubjectScore(academic_rec = stuac,term = term,subject = subjectlist,num = num,session = session,klass = stuacarec.admitted_class,arm = stuacarec.admitted_arm).save()
#                 return HttpResponseRedirect('/reportsheet/addsubject/')
#             else:
#                 stuac = StudentAcademicRecord.objects.get(student = stuacarec,term = term1)
#                 if SubjectScore.objects.filter(academic_rec = stuac,term = term1,subject = subjectlist).count() == 0:
#                     SubjectScore(academic_rec = stuac,term = term1,subject = subjectlist,num = num,session = session,klass = stuacarec.admitted_class,arm = stuacarec.admitted_arm).save()
#                     return HttpResponseRedirect('/reportsheet/addsubject/')
#                 else:
#                    return HttpResponseRedirect('/reportsheet/addsubject/')
#         else:
#             form = addsubjectform()
#         return render(request,'reportsheet/addsubject.html',{'form':form,'varerr':varerr})
#     else:
#         return HttpResponseRedirect('/login/')


def editsubgrp(request,invid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        if request.method == 'POST':
            cate = request.POST['subjectlist']
            getdetails = SubjectScore.objects.get(id = invid)
            getdetails.subject_group=cate
            getdetails.save()
            return HttpResponseRedirect('/reportsheet/class_list/')
        else:
            return HttpResponseRedirect('/setup/subject/')
    else:
        return HttpResponseRedirect('/login/')


def changesubgrp(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails =  SubjectScore.objects.get(id = acccode)
                subjectlist = Subject_group.objects.all().order_by('id')
                fs = {}
                for k in subjectlist:
                    l = {k.subject_group:k.subject_group}
                    fs.update(l)
                nlist = fs.keys()
                return render(request,'reportsheet/changegrp.html',{'varuser':varuser,'subjectlist':nlist,'varerr':varerr,'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def getmorestudentsubject(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                code = post['userid']
                acccode,ter = str(code).split(':')
                getstu = Student.objects.get(id = acccode)
                session = getstu.admitted_session
                admno = getstu.admissionno
                klass = getstu.admitted_class
                subclass = getstu.subclass
                arm = getstu.admitted_arm
                term = ter
                fullname = getstu.fullname
                subjectlist = Subject.objects.filter(category = subclass, category2 = 'Optional').order_by('num')
                fs = {}
                for k in subjectlist:
                    l = {k.subject:k.subject}
                    fs.update(l)
                nlist = fs.keys()
                chk=tblcf.objects.get(session=session,term=term)
                chkdate = chk.deadline
                if chkdate < date:
                    return render(request,'reportsheet/checkbackcf.html',{'ckk':chkdate})

                return render(request,'reportsheet/moresubject.html',{'session':session,
                    'fullname':fullname,
                    'admno':admno,
                    'subjectlist':nlist,
                    'klass':klass,
                    'subclass':subclass,
                    'arm':arm,
                    'term':ter})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def deletemoresubject(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)

                post = request.POST.copy()
                vid = post['userid']

                getstu = tblsubjectScores.objects.get(id = vid)
                klass = getstu.academic_rec.admitted_class


                bsec = getbusiness_section(user['branch'],klass)
                dent = tblde.objects.get(branch=user['branch'],section=bsec['bsec'])


                if dent.status == 1:

                    return render(request,'reportsheet/deletemoresubject.html',{'details':getstu})

                else:
                    return render(request,'reportsheet/noedit.html')
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getmoresubject(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user=ratifyuser(varuser)

                post = request.POST.copy()

                code = post['userid']
                acccode,ter = str(code).split(':')

                getstu = tblStudentAcademicRecord.objects.get(id = acccode)
                klass = getstu.admitted_class
                dept = getstu.subclass
                term = getstu.term
                arm=getstu.admitted_arm


                bsec = getbusiness_section(user['branch'],klass)

                dent = tblde.objects.get(branch=user['branch'],section=bsec['bsec'])

                subjects = tblbusinesssubject.objects.filter(branch=user['branch'],
                    category='Compulsory', status= 1)



                if dent.status == 1:
                    sdept= tblplatformsubjectdept.objects.get(dept = dept)

                    bdept= tblbusinesssubjectdept.objects.get(department = sdept,
                        branch= user['branch'],
                        section=bsec['bsec'],
                        subsection=bsec['bsubsec'])


                    subject_plate = subjects.filter(section=bsec['bsec'],subsection=bsec['bsubsec'],department=bdept)

                    subb = tblsubjectScores.objects.filter(academic_rec=getstu)

                    fs = {}
                    for k in subject_plate:
                        l = {k.subject:k.subject}
                        fs.update(l)
                    nlist = fs.keys()

                    sub_subjects = set(s.subject for s in subb)

                    # Difference: subjects in nlist but not in sub_subjects
                    diff_nlist = nlist - sub_subjects



                    if not diff_nlist:
                        msg = f'{getstu.student.surname} {getstu.student.firstname} Your subjects are  complete'
                        return render(request,'student/selectloan.html',{'msg':msg})






                    return render(request,'reportsheet/moresubject.html',{'session':user['sessions'],'fullname':getstu,
                        # 'admno':admno,
                        # 'subjectlist':nlist,
                        'subjectlist':diff_nlist,
                        'klass':klass,
                        'subclass':dept,
                        'arm':arm,
                        'term':term})
                else:
                    return render(request,'reportsheet/noedit.html')


            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def addmoresubject(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        # user = tbluserprofile.objects.get(username = varuser)
        # uenter = user.expensedecription
        varerr =''
        getdetails =''
        term_l = ['First','Second','Third']
        term_2 = ['Second','Third']
        if request.method == 'POST':
            admno = request.POST['admno']
            session = request.POST['session']
            term1 = request.POST['term']
            subclass = request.POST['subclass']
            subjectlist = request.POST['subjectlist']


            stuacarec = Student.objects.get(admissionno = admno,
                admitted_session = session,
                gone=False)
            # if term == 'First':

            for tt in term_l:
                try:
                    StudentAcademicRecord.objects.get(student = stuacarec,term = tt)

                except:
                    StudentAcademicRecord(student=stuacarec,
                        klass=stuacarec.admitted_class,
                        arm=stuacarec.admitted_arm,
                        term=tt,
                        session=stuacarec.admitted_session).save()


                    academic_record=StudentAcademicRecord.objects.get(student=stuacarec,term=tt)

                    AffectiveSkill(academic_rec=academic_record).save()
                    PsychomotorSkill(academic_rec=academic_record).save()

            gets = Subject.objects.get(subject = subjectlist,category=subclass)

            num = gets.num

            if term1 == 'First':
                for tk in term_l:
                    stuac = StudentAcademicRecord.objects.get(student = stuacarec,term = tk)

                    try:

                        SubjectScore.objects.get(academic_rec = stuac,
                            term = tk,
                            subject = subjectlist)

                    except:

                           SubjectScore(academic_rec = stuac,
                            term = tk,
                            subject = subjectlist,
                            num = num,
                            session = session,
                            klass = stuacarec.admitted_class,
                            arm = stuacarec.admitted_arm).save()


            elif term1 == 'Second':
                for tk in term_2:
                    stuac = StudentAcademicRecord.objects.get(student = stuacarec,term = tk)

                    try:

                        SubjectScore.objects.get(academic_rec = stuac,
                            term = tk,
                            subject = subjectlist)

                    except:

                           SubjectScore(academic_rec = stuac,
                            term = tk,
                            subject = subjectlist,
                            num = num,
                            session = session,
                            klass = stuacarec.admitted_class,
                            arm = stuacarec.admitted_arm).save()


            elif term1 == 'Third':

                stuac = StudentAcademicRecord.objects.get(student = stuacarec,term = term1)

                try:

                    SubjectScore.objects.get(academic_rec = stuac,
                        term = term1,
                        subject = subjectlist)

                except:

                       SubjectScore(academic_rec = stuac,term = term1,
                        subject = subjectlist,num = num,
                        session = session,
                        klass = stuacarec.admitted_class,
                        arm = stuacarec.admitted_arm).save()


            return HttpResponseRedirect('/reportsheet/secondary_cf/%s/%s/%s/'%(str(session).replace('/','j'),str(admno).replace('/','k'),str(term1).replace(' ','m')))
        else:
            form = addsubjectform()
        return render(request,'reportsheet/addsubject.html',{'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')

def secondary_cf(request,session,admn,term):
    varuser = request.session['userid']
    sec = ''
    for j in appused.objects.all():
        sec = j.secondary
    if sec is True :
        pass
    else:
        return HttpResponseRedirect('/reportsheet/access-denied/')
    session = str(session).replace('j','/')
    admno = str(admn).replace('k','/')
    term = str(term).replace('m',' ')
    stud = Student.objects.get(admissionno=admno,admitted_session=session,gone=False)
    acadec = StudentAcademicRecord.objects.get(student=stud,term=term)
    cf = SubjectScore.objects.filter(academic_rec=acadec,term =term)
    return render(request,'reportsheet/stu_sub.html',{'getdetails':cf,'stuid':stud.id,'session':stud.admitted_session,'arm':stud.admitted_arm, 'varuser':varuser,'admno':admno,'term':term,'name':stud.fullname,'klass':stud.admitted_class})




def confirmdeletemoresubject(request,pid):
    if  "userid" in request.session:
        getstu = SubjectScore.objects.get(id = pid)
        session = getstu.academic_rec.student.admitted_session
        admno = getstu.academic_rec.student.admissionno
        term1=getstu.term
        getstu.delete()
        return HttpResponseRedirect('/reportsheet/secondary_cf/%s/%s/%s/'%(str(session).replace('/','j'),str(admno).replace('/','k'),str(term1).replace(' ','m')))
    else:
        return HttpResponseRedirect('/login/')




def principalcomment(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)

        if user['admin']:
            return render(request,'reportsheet/principalcomment.html',{'varuser':user['varuser'],
                    'company':user['company'],
                    'session':user['sessions'],
                    'pincode':user['pincode']})

        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')

    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getstudentprincipalcomment(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,arm,term,report_type = acccode.split(':')


                getstu = tblStudentAcademicRecord.objects.filter(branch=user['branch'],
                    admitted_class=klass,
                    admitted_arm=arm,
                    admitted_session=session,
                    term=term,
                    gone=False).select_related('student').order_by('student__surname')

                vv={'data':getstu, 'klass':klass,'arm':arm,'term':term,'report_type':report_type}


                return render(request,'reportsheet/princomment.html',vv)

    return HttpResponseRedirect('/login/')


@csrf_exempt
def getprincipalcomment(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                report_type,vid=acccode.split(':')
                getdetails = tblStudentAcademicRecord.objects.get(id = vid)
                cv = {'getdetails':getdetails,'report_type':report_type}

                return render(request,'reportsheet/editprincipalcomment.html',cv)

    return HttpResponseRedirect('/login/')


def editcommentprin(request,vid):
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =''
        getdetails = ''
        if request.method == 'POST':
            report_type=request.POST['report_type']
            comments = request.POST['principal_comment']

            getdetails = tblStudentAcademicRecord.objects.get(id = vid)

            if report_type == 'End term':
                getdetails.principal_comment_end = comments
            else:
                getdetails.principal_comment_mid = comments
            getdetails.save()
            return HttpResponseRedirect('/reportsheet/principalcomment/')

    return HttpResponseRedirect('/login/')





def addsubject4pry(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.expensedecription
        if ClassTeacher.objects.filter(teachername = varuser).count() == 0 :
            return HttpResponseRedirect('/reportsheet/access-denied/')
        sec = ''
        pry = ''
        for j in appused.objects.all():
            pry = j.primary
            sec = j.secondary
        if pry is True :
            pass
        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails =''
        if request.method == 'POST':
            form = addsubjectform(request.POST) # A form bound to the POST data
            if form.is_valid():
                expenses = form.cleaned_data['expenses']
                return HttpResponseRedirect('/bill/expensesname/')
        else:
            form = addsubjectform()
        return render(request,'reportsheet/capry.html',{'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')

def getsubject4studentpry(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                getdetails = ''
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,arm,term,student = acccode.split(':')
                getstu = Student.objects.get(admitted_class = klass,admitted_arm=arm,admitted_session = session,fullname = student)
                if StudentAcademicRecord.objects.filter(student = getstu,term = term):
                    comm = StudentAcademicRecord.objects.get(student = getstu,term = term)
                    getdetails = SubjectScore.objects.filter(session = session,klass = klass, arm = arm,term = term,academic_rec = comm).order_by('num')
                return render(request,'reportsheet/subjectpry.html',{'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

def getclassaffpry(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                state = acccode
                kk = []
                sdic = {}
                data = ClassTeacher.objects.filter(teachername = varuser,session = state).exclude(klass__startswith ='J').exclude(klass__startswith ='S').order_by('klass')
                for j in data:
                    j = j.klass

                    s = {j:j}
                    sdic.update(s)
                klist = sdic.values()
                for p in klist:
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


def indreport(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user= tbluserprofile.objects.get(username=varuser)
        uenter = user.reportsheet
        if uenter is False:
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr = ''
        getdetails= ''
        bal = 250

        school = get_object_or_404(School,pk=1)
        if request.method == 'POST':
            form = indreportform(request.POST)
            if form.is_valid():
                session = form.cleaned_data['session']
                term = form.cleaned_data['term']
                admno = form.cleaned_data['admno']
                Pin = form.cleaned_data['Pin']
                replist = []
                varclas=[]
                varused= 0
                varurem = 0
                if Student.objects.filter(admissionno=admno,admitted_session=session).count()==0:
                    varerr= 'ADMISSION NUMBER NOT FOUND'
                    form = indreportform()
                    return render_to_response ('reportsheet/indreport.html',{'form':form, 'varerr':varerr})


                if tblrpin.objects.filter(rpin=Pin).count()== 0:
                    varerr= 'PLEASE CHECK THE PIN AND TRY AGAIN'
                    return render(request,'reportsheet/indreport.html',{'varerr':varerr,'form':form})


                if tblexpress.objects.filter(pin = Pin):
                    usd = tblexpress.objects.get(pin=Pin)
                    usdpin = usd.pin
                    usdterm = usd.term
                    usdsession = usd.session
                    usdadmno = usd.admno
                    if usdadmno == admno and usdterm==term and usdsession==session and usdpin==Pin:
                        varu = count( Pin)
                        if varu >='5':
                           varerr= 'PIN ALREADY USED '+ varu + ' TIMES'
                           return render(request,'reportsheet/indreport.html',{'varerr':varerr,'form':form})
                        else:
                            varused= int(varu) +1
                            tblexpress.objects.filter(pin=  Pin).update(count= varused)
                            varurem =5 - varused
                    else:
                       varerr= 'THIS PIN HAS BEEN USED'
                       return render(request,'reportsheet/indreport.html',{'varerr':varerr,'form':form})
                else:
                    totbil = printbill (admno,session,term)
                    allowable_debt = 0.15 * int(totbil)
                    allowable_debt = locale.format('%.0f',allowable_debt)
                    allowable_debt= int(allowable_debt) # what i can owe

                    acc=tblaccount.objects.get(acccode = admno)
                    actual_debt = acc.accbal
                    actual_debt = int(actual_debt) # what i'm actually owing
                    bal = actual_debt
                    if allowable_debt <= actual_debt:
                        varerr = "KINDLY UPDATE YOUR WARD'S ACCOUNT " #+totbil+ '  ' +str(actual_debt)
                        return render(request,'reportsheet/indreport.html',{'varerr':varerr,'form':form})
                    else:
                        st = Student.objects.get(admissionno=admno, admitted_session=session)
                        tblexpress(count=1,session=session, admno=admno, klass=st.admitted_class, term=term,pin=Pin).save()
                        varurem = 4

              ##########  calc. total bill for the term ******************
                totbil = printbill (admno,session,term)
                allowable_debt = 0.15 * int(totbil)
                allowable_debt = locale.format('%.0f',allowable_debt)
                allowable_debt= int(allowable_debt) # what i can owe
############## cal account balaance *************************************
                acc=tblaccount.objects.get(acccode = admno)
                actual_debt = acc.accbal
                actual_debt = int(actual_debt) # what i'm actually owing
                bal = actual_debt


                classtot = 0
                totsub = 0
                totalmarkcount = 0
                st = Student.objects.get(admissionno=admno, admitted_session=session)
                if term == "First":
                    stuno1 = Student.objects.filter(
                        admitted_session = session,
                        first_term = 1, admitted_class = st.admitted_class,
                        admitted_arm = st.admitted_arm,gone = False).count()
                    stuinfo = Student.objects.get(
                        admitted_session = session,
                        admissionno = admno,
                        first_term = 1)
                elif term == "Second":
                    stuno1 = Student.objects.filter(admitted_session = session,second_term = 1, admitted_class = st.admitted_class,admitted_arm = st.admitted_arm,gone = False).count()
                    stuinfo = Student.objects.get(admitted_session = session, admissionno = admno, second_term = 1)
                else:
                    stuno1 = Student.objects.filter(admitted_session = session,third_term = 1,term = term, admitted_class = varclass,admitted_arm = vararm,gone = False).count()
                    stuinfo = Student.objects.get(admitted_session = session, admissionno = admno, third_term = 1,term=term)
                varclass= stuinfo.admitted_class
                vararm = stuinfo.admitted_arm
                varclas=varclass[0]
                getgrading=gradingsys.objects.filter(classsub__startswith = varclas)

                if StudentAcademicRecord.objects.filter(student = stuinfo,term = term):
                    acaderec = StudentAcademicRecord.objects.get(student = stuinfo,term = term)
                    affskill = AffectiveSkill.objects.get(academic_rec = acaderec)
                    psycho = PsychomotorSkill.objects.get(academic_rec = acaderec)
                    subsco = SubjectScore.objects.filter(academic_rec = acaderec,term = term).order_by('num')
                    totsub = SubjectScore.objects.filter(academic_rec = acaderec,term = term).count()
                    totalmark2 = 0
                    if SubjectScore.objects.filter(academic_rec = acaderec,session = session,term = term):
                        totalmark = SubjectScore.objects.filter(academic_rec = acaderec,session = session,term = term).aggregate(Sum('end_term_score'))
                        totalmark2 = totalmark['end_term_score__sum']
                        totalmarkcount = SubjectScore.objects.filter(academic_rec = acaderec,session = session,term = term).count()
                        rtotal = int(totalmark2)
                        if float(totsub) == 0:
                            perc = 0
                        else:
                            perc = float(rtotal)/float(totsub)
                        classtot += rtotal
                        ks = totalmarkcount * 100
                        totsub += ks
                        jdic = {'studentinfo':stuinfo,'academic':acaderec,'affective':affskill,'pyscho':psycho,'subject':subsco,'totalmark':rtotal,'getgrading':getgrading,'percentage':locale.format("%.2f",perc,grouping=True)}
                        replist.append(jdic)
                if classtot == 0 or stuno1 == 0:
                   clavg = 0.0
                else:
                    j = classtot/stuno1
                    clavg =j/float(totalmarkcount)


                #varclas= varclass[0]

                if varclas == 'S':
                    return render(request,'reportsheet/reportsss.html',{'form':form,'varu':varurem,'varerr':varerr,'replist':replist,'school':school,'term':term,'stuno':stuno})

                if varclas == 'N' or varclas == 'K' or varclas == 'P':
                    return render(request,'reportsheet/reportnpin.html',{'form':form,'varclas':varclas,'varu':varurem,'bal':bal,'pin':Pin,'varerr':varerr,'replist':replist,'school':school,'term':term,'stuno1':stuno1,'classavg':locale.format("%.2f",clavg,grouping=True)})

                if varclas =='J':
                    return render(request,'reportsheet/reportpin.html',{'form':form,'varclas':varclas,'varu':varurem,'bal':bal,'pin':Pin,'varerr':varerr,'replist':replist,'school':school,'term':term,'stuno1':stuno1,'classavg':locale.format("%.2f",clavg,grouping=True)})


            else:
                varerr='FILL OUT ALL BOXES'
                return render(request,'reportsheet/indreport.html',{'form':form, 'varerr':varerr})
        else:
            form = indreportform()
            return render(request,'reportsheet/indreport.html',{'form':form,})
    else:
        return HttpResponseRedirect('/login/')

def reportopt(request):
    if "userid" in request.session:
        return render(request,'reportsheet/select.html')
    else:
        return HttpResponseRedirect('/login/')

        # user=tbluserprofile.objects.get(username=varuser)
        # uenter=user.createuser
        # if uenter is False:
        #     return HttpResponseRedirect('/welcome/')



def reportsheets(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)
        folder_code = user['branch'].branch_code

        if user['admin'] or user['classteacher']:

            varerr =''
            getdetails =''

            if request.method == 'POST':
                session = request.POST['sessions']
                klass = request.POST['klass']
                term = request.POST['term']
                arm = request.POST['arm']

                replist = []
                varbeg = klass[0]
                bsec=getbusiness_section(user['branch'],klass)

                gh = tblrunp.objects.filter(branch=user['branch'] , session = user['sessions'], term=term, klass=klass,
                    arm=arm,reportsheet='End term')

                gh_count =gh.count()

                dddt = datetime.datetime.now()
                mytime = dddt.time()
                ddate =dddt.date()


                if gh_count == 1:
                    gh_new = gh.get()

                    if gh_new.status == 1:
                        endtermstarts(user['branch'], session,term,klass,arm)

                    gh_new.status=0
                    gh_new.save()

                else:
                    tblrunp_code = generate_code()
                    tblrunp(branch=user['branch'] ,session = session,
                        klass=klass,
                        term=term,
                        arm=arm,
                        tblrunp_code=tblrunp_code,
                        time=mytime,
                        status = 0,
                        reportsheet='End term').save()

                endtermstarts(user['branch'] ,session,term,klass,arm)


                getgrading = tblcognitivegrade.objects.filter(branch=user['branch'], section=bsec['bsec'],subsection=bsec['bsubsec'])



                nextterm = tblterm.objects.filter(branch=user['branch'],session=user['sessions'])


                allstuinfo = tblStudentAcademicRecord.objects.filter(branch=user['branch'], admitted_session=session,
                    gone = False)


                allaffective = AffectiveSkill.objects.filter(branch=user['branch'],academic_rec__in = allstuinfo)
                allpsycho= PsychomotorSkill.objects.filter(branch=user['branch'],academic_rec__in = allstuinfo)

                if bsec['bsubsec'].subsection.subsection == 'Senior Secondary' :

                    allsubsco= tblsubjectScores.objects.filter(branch=user['branch'],academic_rec__in = allstuinfo,term_score__gt=5)

                else:
                    allsubsco= tblsubjectScores.objects.filter(branch=user['branch'],academic_rec__in = allstuinfo)

                if term == 'First':
                    stuinfo=allstuinfo.filter(term=term,admitted_class=klass,admitted_arm=arm)

                    for acaderec in stuinfo:
                        affective=allaffective.get(academic_rec=acaderec)
                        affective_data =affective.affective_data

                        psycho= allpsycho.get(academic_rec=acaderec)
                        psycho_data = psycho.psycho_data

                        subsco = allsubsco.filter(academic_rec = acaderec)

                        totalmark = 0
                        if subsco.count()>0:
                            totalmarks=subsco.aggregate(Sum('term_score'))
                            totalmark = totalmarks['term_score__sum']
                        else:
                            totalmark=0


                        jdic = {'totalmark':totalmark,
                                'studentinfo':acaderec,
                                'affective_data':affective_data,
                                'psycho_data':psycho_data,
                                'grading':getgrading,
                                'academic':acaderec,
                                'subject':subsco}

                        replist.append(jdic)

                    next_term1 = nextterm.get(term = 'Second')
                    next_term1=next_term1.start_date

                    if bsec['bsubsec'].subsection.subsection == 'Junior Secondary' :
                        return render(request,"reportsheet/" + folder_code + '/schoolside_endterm_j.html',{
                            'varuser':user['varuser'],
                            'company':user['company'],
                            'date':ddate,
                            'replist':replist,
                            'term':term,
                            'next_term':next_term1})

                    if bsec['bsubsec'].subsection.subsection == 'Senior Secondary' :

                        return render(request,"reportsheet/" + folder_code + '/schoolside_endterm_s.html',{
                            'varuser':user['varuser'],
                            'company':user['company'],
                            'date':ddate,
                            'replist':replist,
                            'term':term,
                            'next_term':next_term1})

                    else:

                        return render(request,"reportsheet/" + folder_code + '/schoolside_endterm_s.html',{
                            'varuser':user['varuser'],
                            'company':user['company'],
                            'date':ddate,
                            'replist':replist,
                            'term':term,
                            'next_term':next_term1})

                elif term=='Second':
                    stuinfo=allstuinfo.filter(term=term,admitted_class=klass,admitted_arm=arm)

                    for acaderec in stuinfo:
                        affective=allaffective.get(academic_rec=acaderec)
                        affective_data =affective.affective_data

                        psycho= allpsycho.get(academic_rec=acaderec)
                        psycho_data = psycho.psycho_data
                        subsco = allsubsco.filter(academic_rec = acaderec)

                        totalmark = 0
                        if subsco.count()>0:
                            totalmarks=subsco.aggregate(Sum('term_score'))
                            totalmark = totalmarks['term_score__sum']
                        else:
                            totalmark=0


                        student_id = acaderec.student.id
                        acaderec1 = allstuinfo.filter(term='First',student=student_id)

                        if acaderec1.count() == 1:
                            acaderec1 = acaderec1.get()
                            subsco1 = allsubsco.filter(academic_rec=acaderec1)

                            totalmark1=subsco1.aggregate(Sum('term_score'))
                            totalmark1 = totalmark1['term_score__sum']

                        else:
                            totalmark1=0
                            subsco1 =0


                        secsublist = []
                        secdic = {}


                        for h in subsco:
                            fscore=0
                            if subsco1 == 0:
                                fscore= '-'
                            else:
                                fsc = subsco1.filter(academic_rec = acaderec1,subject = h.subject)
                                if fsc.count()==1:
                                    fsc=fsc.get()
                                    fscore = fsc.term_score
                                else:
                                    fscore= '-'


                            secdic ={'secondterm':h,'firstterm':fscore}
                            secsublist.append(secdic)


                        jdic = {'totalmark2':totalmark,
                                'totalmark1':totalmark1,
                                'affective_data':affective_data,
                                'psycho_data':psycho_data,
                                'grading':getgrading,
                                'academic':acaderec,
                                'subject':secsublist}

                        replist.append(jdic)

                        next_term1 = nextterm.get(term = 'Third')
                        next_term1=next_term1.start_date

                    if bsec['bsubsec'].subsection.subsection == 'Junior Secondary' :


                        return render(request,"reportsheet/" + folder_code + '/schoolside_endterm_j2.html',{
                            'varuser':user['varuser'],
                            'company':user['company'],
                            'date':ddate,
                            'replist':replist,
                            'term':term,
                            'next_term':next_term1})



                    elif bsec['bsubsec'].subsection.subsection == 'Senior Secondary' :
                        return render(request,"reportsheet/" + folder_code + '/schoolside_endterm_s2.html',{
                            'varuser':user['varuser'],
                            'company':user['company'],
                            'date':ddate,
                            'replist':replist,
                            'term':term,
                            'next_term':next_term1})

                    else:

                        return render(request,"reportsheet/" + folder_code + '/schoolside_endterm_s.html',{
                            'varuser':user['varuser'],
                            'company':user['company'],
                            'date':ddate,
                            'replist':replist,
                            'term':term,
                            'next_term':next_term1})

                elif term =='Third':


                    next_term1 = nextterm.get(term = 'First')
                    next_term1=next_term1.start_date


                    stuinfo_term=allstuinfo.filter(term=term,admitted_class=klass,admitted_arm=arm)

                    reep = THIRD_TERM_RESULTS(user,bsec,nextterm, getgrading,allstuinfo,stuinfo_term,allsubsco,allaffective,allpsycho)

                    if bsec['bsubsec'].subsection.subsection == 'Junior Secondary' :

                        return render(request,"reportsheet/" + folder_code + '/schoolside_endterm_j3.html',{
                            'varuser':user['varuser'],
                            'company':user['company'],
                            'date':ddate,
                            'replist':reep,
                            'term':term,
                            'next_term':next_term1})



                    elif bsec['bsubsec'].subsection.subsection == 'Senior Secondary' :
                        return render(request,"reportsheet/" + folder_code + '/schoolside_endterm_s3.html',{
                            'varuser':user['varuser'],
                            'company':user['company'],
                            'date':ddate,
                            'replist':reep,
                            'term':term,
                            'next_term':next_term1})

                    else:

                        return render(request,"reportsheet/" + folder_code + '/schoolside_endterm_p3.html',{
                            'varuser':user['varuser'],
                            'company':user['company'],
                            'date':ddate,
                            'replist':reep,
                            'term':term,
                            'next_term':next_term1})


                return HttpResponseRedirect('/reportsheet/reportsheet/')


            else:
                return render(request,'reportsheet/report.html',

                      {'varuser':user['varuser'],
                        'company':user['company'],
                        'session':user['sessions'],
                        'varerr':varerr})

        else:
            return HttpResponseRedirect('/reportsheet/access-denied/')


    else:
        return HttpResponseRedirect('/login/')



#***********************************************treating MID-TERM Report ****************************
def reportsheetmidterm(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails =''
      #  school = get_object_or_404(School, pk=1)
        school=School.objects.get(id =1)
        if request.method == 'POST':
            form = reportsheetmidform(request.POST)
            if form.is_valid():
                session = form.cleaned_data['session']
                klass = form.cleaned_data['klass']
                term = form.cleaned_data['term']
                arm = form.cleaned_data['arm']
                ca = form.cleaned_data['ca']

                if term=='First':
                    stuinfo = Student.objects.filter(first_term=True,
                        admitted_session = session,
                        admitted_class = klass,
                        admitted_arm = arm,
                        gone = False).order_by('fullname')
                    stuno = Student.objects.filter(first_term=True,
                        admitted_session = session,
                        admitted_class = klass,
                        admitted_arm = arm,
                        gone = False).count()
                elif term=='Second':
                    stuinfo = Student.objects.filter(second_term=True,
                        admitted_session = session,
                        admitted_class = klass,
                        admitted_arm = arm,
                        gone = False).order_by('fullname')
                    stuno = Student.objects.filter(second_term=True,
                        admitted_session = session,
                        admitted_class = klass,
                        admitted_arm = arm,
                        gone = False).count()
                else:
                    stuinfo = Student.objects.filter(third_term=True,
                        admitted_session = session,
                        admitted_class = klass,
                        admitted_arm = arm,
                        gone = False).order_by('fullname')
                    stuno= Student.objects.filter(third_term=True,
                        admitted_session = session,
                        admitted_class = klass,
                        admitted_arm = arm,
                        gone = False).count()


                try:
                  codi = ClassTeacher.objects.get(klass=klass,session=session,teachername='N/A')
                except:
                  codi='Not Available'
                if ca == '1st CA':
                    replist = []
                    varbeg = klass[0]
                    for j in stuinfo:
                        totsub = 0
                        acaderec = StudentAcademicRecord.objects.get(student = j,term = term)
                        psycho = PsychomotorSkill.objects.get(academic_rec = acaderec)
                        subsco = SubjectScore.objects.filter(academic_rec = acaderec).order_by('num')
                        totsub = SubjectScore.objects.filter(academic_rec = acaderec).count()
                        msublist = []
                        for jj in subsco:
                            fca = jj.first_ca
                            totalperc1 = fca/20
                            totalperc = totalperc1 * 100
                            if varbeg == 'S':
                                remark = seniorgrade(float(totalperc))
                            else:
                                remark = juniorgrade(float(totalperc))
                            msub = {'subject':jj.subject,
                            'first_ca':fca,
                            'totalperc':locale.format("%.1f",totalperc,grouping=True),
                            'remark':remark['remark'],
                            'grade':remark['grade'],
                            'teacher':jj.subject_teacher}
                            msublist.append(msub)
                        #****************all i need in report******************************
                        jdic = {'date':date,
                        'codi':codi,
                        'studentinfo':j,
                        'academic':acaderec,
                        'pyscho':psycho,
                        'subject':msublist}
                        replist.append(jdic)

                    return render(request,'reportsheet/midreport1.html',{'session':session,
                        'form':form,
                        'varuser':varuser,
                        'varerr':varerr,
                        'replist':replist,
                        'school':school,
                        'term':term})

                elif ca == '2nd CA':
                    replist = []
                    varbeg = klass[0]
                    for j in stuinfo:
                        totsub = 0
                        acaderec = StudentAcademicRecord.objects.get(student = j,term = term)
                        psycho = PsychomotorSkill.objects.get(academic_rec = acaderec)
                        subsco = SubjectScore.objects.filter(academic_rec = acaderec).order_by('num')
                        totsub = SubjectScore.objects.filter(academic_rec = acaderec).count()
                        msublist = []
                        for jj in subsco:
                            sca = jj.second_ca
                            totalperc1 = sca/20
                            totalperc = totalperc1 * 100
                            if varbeg == 'S':
                                remark = seniorgrade(float(totalperc))
                            else:
                                remark = juniorgrade(float(totalperc))
                            msub = {'subject':jj.subject,
                            'second_ca':sca,
                            'totalperc':locale.format("%.1f",totalperc,grouping=True),
                            'remark':remark['remark'],
                            'grade':remark['grade'],
                            'teacher':jj.subject_teacher}
                            msublist.append(msub)
                        #****************all i need in report******************************
                        jdic = {'date':date,
                        'codi':codi,
                        'studentinfo':j,
                        'academic':acaderec,
                        'pyscho':psycho,
                        'subject':msublist}
                        replist.append(jdic)

                    return render(request,'reportsheet/midreport2.html',{
                        'session':session,
                        'varuser':varuser,
                        'form':form,
                        'varerr':varerr,
                        'replist':replist,
                        'school':school,
                        'term':term})
        else:
            form = reportsheetmidform()
        return render(request,'reportsheet/reportmid.html',{'varuser':varuser,'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')




#*****************************************************************************************************
def broadsheet(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails =''
        school = get_object_or_404(School, pk=1)
        if request.method == 'POST':
            form = broadsheetform(request.POST)
            if form.is_valid():
                session = form.cleaned_data['session']
                klass = form.cleaned_data['klass']
                term = form.cleaned_data['term']
                arm = form.cleaned_data['arm']
                y1,y2 =session.split('/')
                filename=klass+ arm+y2+'.xls'
                #***********************************************getting the subjects
                if arm=='SCIENCE':
                    category='Science'

                elif arm == 'ART':
                    category='Art'

                elif arm == 'COMMERCIAL':
                    category='Commercial'
                else:
                    category='JS'

                k= Subject.objects.filter(category=category).order_by('num')


                subjdic = {}

                for sub in k:
                    jk = {sub.subject:sub.subject}
                    subjdic.update(jk)

                sublist = subjdic.keys() #subject list

                #print 'the subject list :',sublist
                #*************************************************************************

                if klass.startswith('S'):


                    ll = bsheetforsa(term,session,klass,arm)




                    response = HttpResponse(content_type="application/ms-excel")


                    response['Content-Disposition'] = 'attachment; filename= "{}"'.format(filename)


                    wb = xlwt.Workbook()
                    ws = wb.add_sheet('broadsheet')
                    ws.write(0, 28, school.name)
                    ws.write(1, 28, school.address)
                    ws.write(2, 28, '%s %s %s Term Broad Sheet for %s Session' %(klass,arm, term, session) )


                    if term == 'First':

                        df = ['CA','EXAM','TOTAL']
                        b= 2
                        v = 3
                        for p in sublist:
                           ws.write(3, v, p)
                           v += 3
                           for py in df:
                               ws.write(4, b, py)
                               b += 1


                        ws.write(4,0,'Admission No')
                        ws.write(4,1,'Student Name')


                        ws.write(4, v, 'GRADE')
                        v += 1
                        k = 5
                        for jd in ll:

                           kp=2
                           pp=3
                           c = 4
                           ws.write(k, 0, jd['admno'])
                           ws.write(k, 1, jd['stname'])


                           for q in sublist:
                               ws.write(k, kp, jd['tca'][q])
                               kp += 3

                               ws.write(k, pp, jd['texam'][q])
                               pp += 3

                               ws.write(k, c, jd['end_term_score'][q])
                               c += 3

                           c=c-1

                           ws.write(k, c, jd['grade'])
                           k += 1


                        wb.save(response)

                    elif term == 'Second':
                        df = ['1st','CA','EXAM','AVE']

                        b= 2
                        v = 3
                        g=4
                        for p in sublist:
                           ws.write(3, v, p)
                           v += 4
                           for py in df:
                               ws.write(4, b, py)
                               b += 1


                        ws.write(4,0,'Admission No')
                        ws.write(4,1,'Student Name')

                        ws.write(4, v, 'TOTAL')
                        v += 1
                        ws.write(4, v, 'AVG')
                        v += 1
                        ws.write(4, v, 'POSITION')

                        v += 1
                        ws.write(4, v, 'GRADE')



                        k = 5
                        for jd in ll:

                           kp=2
                           pp=3
                           c = 4
                           fg=5
                           qf=6
                           RE=7


                           ws.write(k, 0, jd['studentlist']['admno'])
                           ws.write(k, 1, jd['studentlist']['stname'])

                           for q in sublist:
                               ws.write(k, kp, jd['studentlist']['first_term'][q])
                               kp += 4

                               ws.write(k, pp, jd['studentlist']['tca'][q])
                               pp += 4

                               ws.write(k, c, jd['studentlist']['texam'][q])
                               c += 4

                               ws.write(k, fg, jd['studentlist']['averages'][q])
                               fg += 4


                           c=c-1

                           ws.write(k, c, jd['studentlist']['totalscore'])
                           c += 1


                           ws.write(k, c, '%.2f'%jd['studentlist']['avgscore'])
                           c += 1


                           ws.write(k, c, jd['pos'])
                           c += 1

                           ws.write(k, c, jd['studentlist']['grade'])
                           k += 1







                        wb.save(response)

                    elif term == 'Third':

                        df = ['1st','2nd','CA','EXAM','AVE']
                        b= 2
                        v = 3
                        g=4
                        for p in sublist:
                           ws.write(3, v, p)
                           v += 5
                           for py in df:
                               ws.write(4, b, py)
                               b += 1


                        ws.write(4,0,'Admission No')
                        ws.write(4,1,'Student Name')



                        ws.write(3, v, 'TOTAL')
                        v += 1
                        ws.write(3, v, 'AVG')
                        v += 1
                        ws.write(3, v, 'POSITION')

                        v += 1
                        ws.write(3, v, 'GRADE')

                        k = 5

                        for jd in ll:

                           kp=2
                           pp=3
                           c = 4
                           ff=5
                           qf=6
                           RE=7
                           ws.write(k, 0, jd['studentlist']['admno'])
                           ws.write(k, 1, jd['studentlist']['stname'])

                           for q in sublist:
                               ws.write(k, kp, jd['studentlist']['first_term'][q])
                               kp += 5

                               ws.write(k, pp, jd['studentlist']['second_term'][q])
                               pp += 5

                               ws.write(k, c, jd['studentlist']['tca'][q])
                               c += 5

                               ws.write(k, ff, jd['studentlist']['texam'][q])
                               ff += 5
                               ws.write(k, qf, jd['studentlist']['annual'][q])
                               qf += 5

                           c=c-1

                           ws.write(k, c, jd['studentlist']['totalscore'])
                           c += 1

                           ws.write(k, c, '%.2f'%jd['studentlist']['avgscore'])
                           c += 1

                           ws.write(k, c, jd['pos'])
                           c += 1
                           ws.write(k, c, jd['studentlist']['grade'])
                           k += 1


                    wb.save(response)
                    return response

                else: #for JS Students

                   ll = matola(term,session,klass,arm,category)
                   response = HttpResponse(content_type="application/ms-excel")

                   response['Content-Disposition'] = 'attachment; filename= "{}"'.format(filename)


                   wb = xlwt.Workbook()
                   ws = wb.add_sheet('broadsheet')
                   ws.write(0, 35, school.name)
                   ws.write(1, 35, school.address)
                   ws.write(2, 35, '%s %s %s Term Broad Sheet for %s Session' %(klass,arm, term, session) )



                   if term == 'First':

                       df = ['CA','EXAM','TOTAL']
                       b= 2
                       v = 3
                       for p in sublist:
                           ws.write(3, v, p)
                           v += 3
                           for py in df:
                               ws.write(4, b, py)
                               b += 1


                       ws.write(4,0,'Admission No')
                       ws.write(4,1,'Student Name')


                       ws.write(4, v, 'TOTAL SCORE')
                       v += 1
                       ws.write(4, v, 'AVERAGE SCORE')
                       v += 1
                       ws.write(4, v, 'POSITION')


                       k = 5
                       for jd in ll:

                           kp=2
                           pp=3
                           c = 4
                           ws.write(k, 0, jd['studentlist']['admno'])
                           ws.write(k, 1, jd['studentlist']['stname'])


                           for q in sublist:
                               ws.write(k, kp, jd['studentlist']['tca'][q])
                               kp += 3

                               ws.write(k, pp, jd['studentlist']['texam'][q])
                               pp += 3

                               ws.write(k, c, jd['studentlist']['end_term_score'][q])
                               c += 3

                           c=c-1

                           ws.write(k, c, jd['studentlist']['totalscore'])
                           c += 1


                           ws.write(k, c, '%.2f'%jd['studentlist']['avgscore'])
                           c += 1


                           ws.write(k, c, jd['pos'])
                           k += 1


                   elif term == 'Second':

                       df = ['1st','CA','EXAM','AVE']
                       b= 2
                       v = 3
                       g=4
                       for p in sublist:
                           ws.write(3, v, p)
                           v += 4
                           for py in df:
                               ws.write(4, b, py)
                               b += 1


                       ws.write(4,0,'Admission No')
                       ws.write(4,1,'Student Name')


                       ws.write(4, v, 'TOTAL')
                       v += 1
                       ws.write(4, v, 'AVG')
                       v += 1
                       ws.write(4, v, 'POSITION')

                       v += 1
                       ws.write(4, v, 'GRADE')

                       # v += 1
                       # ws.write(4, v, 'Remarks')
                       k = 5
                       for jd in ll:

                           kp=2
                           pp=3
                           c = 4
                           ff=5
                           qf=6
                           RE=7

                           ws.write(k, 0, jd['studentlist']['admno'])
                           ws.write(k, 1, jd['studentlist']['stname'])

                           for q in sublist:
                               ws.write(k, kp, jd['studentlist']['first_term'][q])
                               kp += 4

                               ws.write(k, pp, jd['studentlist']['tca'][q])
                               pp += 4

                               ws.write(k, c, jd['studentlist']['texam'][q])
                               c += 4

                               ws.write(k, ff, jd['studentlist']['averages'][q])
                               ff += 4

                           c=c-1

                           ws.write(k, c, jd['studentlist']['totalscore'])
                           c += 1


                           ws.write(k, c, '%.2f'%jd['studentlist']['avgscore'])
                           c += 1


                           ws.write(k, c, jd['pos'])
                           c += 1

                           ws.write(k, c, jd['studentlist']['grade'])
                           k += 1



                   elif term == 'Third':


                       df = ['1st T','2nd T','CA','EXAM','AVE']


                       b= 2
                       v = 3
                       g=4
                       for p in sublist:
                           ws.write(3, v, p)
                           v += 5
                           for py in df:
                               ws.write(4, b, py)
                               b += 1


                       ws.write(4,0,'Admission No')
                       ws.write(4,1,'Student Name')


                       ws.write(3, v, 'TOTAL')
                       v += 1
                       ws.write(3, v, 'AVG')
                       v += 1
                       ws.write(3, v, 'POSITION')

                       v += 1
                       ws.write(3, v, 'GRADE')

                       k = 5
                       for jd in ll:

                           kp=2
                           pp=3
                           c = 4
                           ff=5
                           qf=6
                           RE=7
                           ws.write(k, 0, jd['studentlist']['admno'])
                           ws.write(k, 1, jd['studentlist']['stname'])

                           for q in sublist:
                               ws.write(k, kp, jd['studentlist']['first_term'][q])
                               kp += 5

                               ws.write(k, pp, jd['studentlist']['second_term'][q])
                               pp += 5

                               ws.write(k, c, jd['studentlist']['tca'][q])
                               c += 5

                               ws.write(k, ff, jd['studentlist']['texam'][q])
                               ff += 5
                               ws.write(k, qf, jd['studentlist']['annual'][q])
                               qf += 5

                           c=c-1

                           ws.write(k, c, jd['studentlist']['totalscore'])
                           c += 1

                           ws.write(k, c, '%.2f'%jd['studentlist']['avgscore'])
                           c += 1

                           ws.write(k, c, jd['pos'])
                           c += 1
                           ws.write(k, c, jd['studentlist']['grade'])
                           k += 1


                   wb.save(response)
                return response


        else:
            form = broadsheetform()
        return render(request,'reportsheet/broadsheet.html',{'varuser':varuser,'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')
#*********************************************


def broadsheet_ori(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.createuser
        if uenter is False :
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails =''
        school = get_object_or_404(School, pk=1)
        if request.method == 'POST':
            form = broadsheetform(request.POST)
            if form.is_valid():
                session = form.cleaned_data['session']
                klass = form.cleaned_data['klass']
                term = form.cleaned_data['term']
                arm = form.cleaned_data['arm']
                #***********************************************getting the subjects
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
                #print 'the subject list :',sublist
                #*************************************************************************
                if klass.startswith('S'):
                    ll = bsheetforsa(term,session,klass,arm)
                    response = HttpResponse(content_type="application/ms-excel")
                    response['Content-Disposition'] = 'attachment; filename=broadsheet.xls'
                    wb = xlwt.Workbook()
                    ws = wb.add_sheet('broadsheet')
                    ws.write(0, 2, school.name)
                    ws.write(1, 2, school.address)
                    ws.write(2, 2, '%s %s %s Term Broad Sheet for %s Session' %(klass,arm, term, session) )
                    v = 2
                    ws.write(3,0,'Admission No')
                    ws.write(3,1,'Student Name')
                    for p in sublist:
                        ws.write(3, v, p)
                        v += 1
                    ws.write(3, v, 'GRADE')
                    k = 4
                    for jd in ll:
                       c = 2
                       ws.write(k, 0, jd['admno'])
                       ws.write(k, 1, jd['stname'])
                       for q in sublist:
                           ws.write(k, c, jd['subjects'][q])
                           c += 1
                       ws.write(k, c, jd['grade'])
                       k += 1
                    wb.save(response)
                    # return response
                else:
                   ll = bsheetforja(term,session,klass,arm)
                   response = HttpResponse(content_type="application/ms-excel")
                   response['Content-Disposition'] = 'attachment; filename=broadsheet.xls'
                   wb = xlwt.Workbook()
                   ws = wb.add_sheet('broadsheet')
                   ws.write(0, 2, school.name)
                   ws.write(1, 2, school.address)
                   ws.write(2, 2, '%s %s %s Term Broad Sheet for %s Session' %(klass,arm, term, session) )
                   v = 2
                   ws.write(3,0,'Admission No')
                   ws.write(3,1,'Student Name')
                   for p in sublist:
                       ws.write(3, v, p)
                       v += 1
                   ws.write(3, v, 'TOTAL SCORE')
                   v += 1
                   ws.write(3, v, 'AVERAGE SCORE')
                   v += 1
                   ws.write(3, v, 'POSITION')
                   k = 4
                   for jd in ll:
                       c = 2
                       ws.write(k, 0, jd['studentlist']['admno'])
                       ws.write(k, 1, jd['studentlist']['stname'])
                       for q in sublist:
                           ws.write(k, c, jd['studentlist']['subjects'][q])
                           c += 1
                       ws.write(k, c, jd['studentlist']['totalscore'])
                       c += 1
                       ws.write(k, c, '%.2f'%jd['studentlist']['avgscore'])
                       c += 1
                       ws.write(k, c, jd['pos'])
                       k += 1
                   wb.save(response)
                return response
                # return HttpResponseRedirect('/reportsheet/broadsheet/','response':response)
                # return render(request,'reportsheet/broadsheet.html',{'varuser':varuser,'form':form,'varerr':varerr})
                        #end of position
        else:
            form = broadsheetform()
        return render(request,'reportsheet/broadsheet.html',{'varuser':varuser,'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')

#***********Mid Term Broad Sheet *****************************************
def mid_term_broadsheet(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(username = varuser)
        uenter = user.reportsheet
        if uenter is False :
            return HttpResponseRedirect('/reportsheet/access-denied/')
        varerr =''
        getdetails =''
        school = get_object_or_404(School, pk=1)
        if request.method == 'POST':
            form = broadsheetform(request.POST)
            if form.is_valid():
                session = form.cleaned_data['session']
                klass = form.cleaned_data['klass']
                term = form.cleaned_data['term']
                #***********************************************getting the subjects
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
                #print 'the subject list :',sublist
                #*************************************************************************
                if klass.startswith('S'):
                    ll = mid_term_bsheetfors(term,session,klass)
                    response = HttpResponse(content_type="application/ms-excel")
                    response['Content-Disposition'] = 'attachment; filename=broadsheet.xls'
                    wb = xlwt.Workbook()
                    ws = wb.add_sheet('broadsheet')
                    ws.write(0, 2, school.name)
                    ws.write(1, 2, school.address)
                    ws.write(2, 2, '%s %s Term Broad Sheet for %s Session' %(klass,term, session) )
                    v = 2
                    ws.write(3,0,'Admission No')
                    ws.write(3,1,'Student Name')
                    for p in sublist:
                        ws.write(3, v, p)
                        v += 1
                    ws.write(3, v, 'GRADE')
                    k = 4
                    for jd in ll:
                       c = 2
                       ws.write(k, 0, jd['admno'])
                       ws.write(k, 1, jd['stname'])
                       for q in sublist:
                           ws.write(k, c, jd['subjects'][q])
                           c += 1
                       ws.write(k, c, jd['grade'])
                       k += 1
                    wb.save(response)
                    return response
                else:
                   ll = mid_term_bsheetforj(term,session,klass)
                   response = HttpResponse(content_type="application/ms-excel")
                   response['Content-Disposition'] = 'attachment; filename=broadsheet.xls'
                   wb = xlwt.Workbook()
                   ws = wb.add_sheet('broadsheet')
                   ws.write(0, 2, school.name)
                   ws.write(1, 2, school.address)
                   ws.write(2, 2, '%s %s Term Broad Sheet for %s Session' %(klass,term, session) )
                   v = 2
                   ws.write(3,0,'Admission No')
                   ws.write(3,1,'Student Name')
                   for p in sublist:
                       ws.write(3, v, p)
                       v += 1
                   ws.write(3, v, 'TOTAL SCORE')
                   v += 1
                   ws.write(3, v, 'AVERAGE SCORE')
                   v += 1
                   ws.write(3, v, 'POSITION')
                   k = 4
                   for jd in ll:
                       c = 2
                       ws.write(k, 0, jd['studentlist']['admno'])
                       ws.write(k, 1, jd['studentlist']['stname'])
                       for q in sublist:
                           ws.write(k, c, jd['studentlist']['subjects'][q])
                           c += 1
                       ws.write(k, c, jd['studentlist']['totalscore'])
                       c += 1
                       ws.write(k, c, '%.2f'%jd['studentlist']['avgscore'])
                       c += 1
                       ws.write(k, c, jd['pos'])
                       k += 1
                   wb.save(response)
                   return response
                return render(request,'reportsheet/midtermbroadsheet.html',{'form':form,'varerr':varerr})
                        #end of position
        else:
            form = broadsheetform()
        return render(request,'reportsheet/midtermbroadsheet.html',{'form':form,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')



#*****************************************Taking Care Of Returning function for primary School**************************




#*****************************************Taking Care Of Returning function for Secondary School**************************
def secondary_url(request,session1,klass1,arm1,name1,term1,grp,rep):
    varuser = request.session['userid']
    sec = ''

    staff = tbluserprofile.objects.get(username=varuser,status='ACTIVE')

    ccc = ClassTeacher.objects.filter(teachername = varuser)
    sss = subjectteacher.objects.filter(teachername = varuser)

    for j in appused.objects.all():
        sec = j.secondary
    if sec is True :
        pass
    else:
        return HttpResponseRedirect('/reportsheet/access-denied/')


    session = str(session1).replace('j','/')
    klass = str(klass1).replace('k',' ')
    arm = str(arm1).replace('k',' ')
    grp = str(grp).replace('m',' ')
    grp1 = str(grp).replace(' ','m')
    subject = str(name1).replace('k',' ')
    term = str(term1).replace('0',' ')
    rep=str(rep).replace('p',' ')
    stlist = []

    if grp =='ALL':

        for j in Student.objects.filter(admitted_session = session,admitted_class = klass,admitted_arm = arm,gone = False).order_by('fullname'):
            if StudentAcademicRecord.objects.filter(student = j,session = session,term = term):
                st = StudentAcademicRecord.objects.get(student = j,session = session,term = term)
                if SubjectScore.objects.filter(academic_rec = st,klass = klass,subject = subject,session = session,arm=arm,term =term):
                    gs = SubjectScore.objects.get(academic_rec = st,
                        klass = klass,
                        subject = subject,
                        session = session,
                        arm=arm,
                        term =term)

                    kk = {'id':gs.id,
                    'admissionno':j.admissionno,
                    'fullname':j.fullname,
                    'sex':j.sex,
                    'subject':gs.subject,
                    'term':str(term),
                    'first_ca':gs.first_ca,
                    'second_ca':gs.second_ca,
                    'third_ca':gs.third_ca,
                    'fourth_ca':gs.fourth_ca,
                    'fifth_ca':gs.fifth_ca,
                    'sixth_ca':gs.sixth_ca,
                    'exam_score':gs.end_term_score}
                    stlist.append(kk)
                else:
                    pass

        if rep == 'Mid term':
            # if klass == 'JS 1' or klass == 'SS 1':
            if ccc.count()> 0:
                return render(request,'reportsheet/casecond_cl.htm',{'varuser':varuser,'data':stlist,'session':session,'klass':klass,'arm':arm,'subject':subject,'session1':session1,'klass1':klass1,'arm1':arm1,'name1':name1,'term1':term1,'rep':rep})
            else:
                return render(request,'reportsheet/casecond_t.htm',{'varuser':varuser,'data':stlist,'session':session,'klass':klass,'arm':arm,'subject':subject,'session1':session1,'klass1':klass1,'arm1':arm1,'name1':name1,'term1':term1,'rep':rep})
                # return render(request,'reportsheet/caredirect.htm',{'varuser':varuser,'data':stlist,'session':session,'klass':klass,'arm':arm,'subject':subject,'session1':session1,'klass1':klass1,'arm1':arm1,'name1':name1,'term1':term1})
        elif rep== 'End term':
            if ccc.count()>0:
                return render(request,'reportsheet/caredirect_cl.htm',{'varuser':varuser,'data':stlist,'session':session,'klass':klass,'arm':arm,'subject':subject,'session1':session1,'klass1':klass1,'arm1':arm1,'name1':name1,'term1':term1,'rep':rep})
            else:
                return render(request,'reportsheet/caredirect_t.htm',{'varuser':varuser,'data':stlist,'session':session,'klass':klass,'arm':arm,'subject':subject,'session1':session1,'klass1':klass1,'arm1':arm1,'name1':name1,'term1':term1,'rep':rep})

    else:

        for j in Student.objects.filter(admitted_session = session,admitted_class = klass,gone = False).order_by('fullname'):
            if StudentAcademicRecord.objects.filter(student = j,session = session,term = term):
                st = StudentAcademicRecord.objects.get(student = j,session = session,term = term)
                if SubjectScore.objects.filter(academic_rec = st,klass = klass,subject = subject,session = session,subject_group=grp,term =term):
                    gs = SubjectScore.objects.get(academic_rec = st,
                        klass = klass,
                        subject = subject,
                        session = session,
                        term =term)

                    kk = {'id':gs.id,
                    'admissionno':j.admissionno,
                    'arm':gs.arm,
                    'fullname':j.fullname,
                    'sex':j.sex,
                    'subject':gs.subject,
                    'term':str(term),
                    'first_ca':gs.first_ca,
                    'second_ca':gs.second_ca,
                    'third_ca':gs.third_ca,
                    'fourth_ca':gs.fourth_ca,
                    'fifth_ca':gs.fifth_ca,
                    'sixth_ca':gs.sixth_ca,
                    'exam_score':gs.end_term_score}
                    stlist.append(kk)

        if rep =='Mid term':
            # if klass == 'JS 1' or klass1 == 'SS 1':
                return render(request,'reportsheet/grpbased.html',{'grp1':grp,'varuser':varuser,'data':stlist,'session':session,'klass':klass,'subject':subject,'session1':session1,'klass1':klass1,'grp':grp1,'name1':name1,'term1':term1})
            # else:
                # return render(request,'reportsheet/caredirect.htm',{'varuser':varuser,'data':stlist,'session':session,'klass':klass,'arm':arm,'subject':subject,'session1':session1,'klass1':klass1,'arm1':arm1,'name1':name1,'term1':term1})
        else:
            return render(request,'reportsheet/casecond.htm',{'varuser':varuser,'data':stlist,'session':session,'klass':klass,'arm':arm,'subject':subject,'session1':session1,'klass1':klass1,'arm1':arm1,'name1':name1,'term1':term1})






def selsubject(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)

        if user['admin'] or user['classteacher']:

            return render(request,'reportsheet/perform.html',{
                'varuser':user['varuser'],
                'company':user['company'],
                'session':user['sessions'],
                'pincode':user['pincode']})
        return render(request,'reportsheet/success_t.html',{'varuser':varuser})

    else:
        return HttpResponseRedirect('/login/')




def pefsubject(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                klass,nm= acccode.split(' ')
                kk = []
                sdic = {}

                data = Subject.objects.filter (klass=klass)
                for j in data:
                    j = j.subject
                    s = {j:j}
                    sdic.update(s)
                klist = sdic.values()
                for p in klist:
                   # print 'The Subject :',p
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







@csrf_exempt
def getstudentperf(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,room,subject,periodicity,sort = acccode.split(':')

                if periodicity == '-----':
                    msg = 'Select periodicity'
                    return render(request,'reportsheet/test.html',{'msg':msg})
                elif sort == '-----':
                    msg = 'Select how you would like to sort your report'
                    return render(request,'reportsheet/test.html',{'msg':msg})



                allacaderec= tblStudentAcademicRecord.objects.filter(branch=user['branch'], admitted_session=session,  admitted_class=klass)
                allsubsco = tblsubjectScores.objects.filter(academic_rec__in=allacaderec)
                student_count=5

                if periodicity == 'Annual':
                    acaderec_stream = allacaderec.filter(term='Third')
                    subsco_stream = allsubsco.filter(academic_rec__in=acaderec_stream,subject=subject).order_by('annual_avg').reverse()

                    if sort == 'stream': #sort = stream

                        return render(request,'reportsheet/streamrep.html',{'company':user['company'],
                            'session':session, 'replist':subsco_stream,#[0:student_count],
                            'klass':klass,
                            'subject':subject})

                    else: #sort = classroom
                        acaderec_room = acaderec_stream.filter(admitted_arm=room)
                        subsco_room = subsco_stream.filter(academic_rec__in=acaderec_room)

                        return render(request,'reportsheet/streamrep.html',{'company':user['company'],
                            'session':session,
                            'replist':subsco_room,#[0:student_count],
                            'klass':klass,
                            'arm':room,
                            'subject':subject})

                else: # termly
                    if sort == 'stream': #sort for stream
                        acaderec=acaderec.filter(term=periodicity)
                        subsco = allsubsco.filter(academic_rec__in=acaderec,  subject=subject).order_by('term_score').reverse()

                        return render(request,'reportsheet/streamrep.html',{'company':user['company'],
                            'session':session,
                            'replist':subsco,
                            'klass':klass,
                            'term':periodicity,
                            'subject':subject})




                    else: #sort for classroom
                        acaderec=acaderec.filter(term=periodicity,admitted_arm=room)
                        subsco = allsubsco.filter(academic_rec__in=acaderec,  subject=subject).order_by('term_score').reverse()
                        return render(request,'reportsheet/subjrep.html',{'company':user['company'],
                            'session':session,
                            'replist':subsco,
                            'klass':klass,
                            'arm':room,
                            'term':periodicity,
                            'subject':subject})

                        return render(request,'reportsheet/subjrep.html',{
                                'varuser':user['varuser'],
                                'company':user['company'],
                                'session':user['sessions'],
                                'varerr':varerr})





            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')


def seloverall(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)

        if user['admin'] or user['classteacher']:

            return render(request,'reportsheet/overallperf.html',{
                'varuser':user['varuser'],
                'company':user['company'],
                'session':user['sessions'],
                'pincode':user['pincode']})


        ttt= ClassTeacher.objects.filter(teachername=varuser)
        if ttt.count() > 0: #class teacher
            return render(request,'reportsheet/success_cl.html',{'varuser':varuser})
        else: # subject teacher
            return render(request,'reportsheet/success_t.html',{'varuser':varuser})

    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getstudentoverallperf(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                user = ratifyuser(varuser)
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                session,klass,room,periodicity,sort = acccode.split(':')

                if periodicity == '-----':
                    msg = 'Select periodicity'
                    return render(request,'reportsheet/test.html',{'msg':msg})
                elif sort == '-----':
                    msg = 'Select how you would like to sort your report'
                    return render(request,'reportsheet/test.html',{'msg':msg})

                stdet = []
                allacaderec= tblStudentAcademicRecord.objects.filter(branch=user['branch'], admitted_session=session,  admitted_class=klass)
                allsubsco = tblsubjectScores.objects.filter(academic_rec__in=allacaderec)
                student_count=5



                if periodicity == 'Annual':

                    if sort == 'stream': #sort = stream
                        acaderec=allacaderec.filter(term='Third')

                        subsco_stream = allsubsco.filter(academic_rec__in=acaderec).order_by('annual_avg').reverse()#[0:10]

                        return render(request,'reportsheet/streamrepover.html',{'company':user['company'],

                            'replist':subsco_stream,
                            'klass':klass,
                            'session':session})

                        return render(request,'reportsheet/streamrep.html',{'company':user['company'],
                            'session':session, 'replist':subsco_stream,#[0:student_count],
                            'klass':klass,
                            'subject':subject
                            })


                    else: #sort = classroom


                        allst = allacaderec.filter(admitted_arm=room).order_by('stu_ave2').reverse()


                        return render(request,'reportsheet/subjrep.html',{'session':session,
                            'replist':allst,
                            'klass':klass,
                            'arm':room,
                            'term':periodicity,
                            'session':session})

                else: # termly
                    if sort == 'stream': #sort = stream

                        allst = tblStudentAcademicRecord.objects.filter(session=session,
                            term=periodicity,
                            klass=klass).order_by('stu_ave2').reverse()

                        return render(request,'reportsheet/streamrep.html',{'session':session,

                            'replist':allst,
                            'klass':klass,
                            'term':periodicity,
                            'session':session})

                    else: #sort = classroom



                        allst = tblStudentAcademicRecord.objects.filter(session=session,
                            term=term,
                            arm=room,
                            klass=klass).order_by('stu_ave2').reverse()


                        return render(request,'reportsheet/subjrep.html',{'session':session,
                            'replist':allst,
                            'klass':klass,
                            'arm':room,
                            'term':periodicity,
                            'session':session})



            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

