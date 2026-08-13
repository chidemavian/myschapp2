# Create your views here.

from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import  Http404, HttpResponseRedirect, HttpResponse
from django.contrib.admin.views.decorators import staff_member_required
from django.core.serializers.json import json

from setup.forms import *
from platformowners.utils import *
from setup.models import *
from reportsheet.utils import*

import datetime
from datetime import date



# from sysadmin.models import *
# from student.models import *
# from reportsheet.models import *
# from academics.models import *


import xlrd





def welcomer(request):
    if  "userid" in request.session:
        varuser=request.session['userid']
        user = ratifyuser(varuser)

        return render(request,'setup/success1.html',{
            'varuser':user['varuser'],
            'company':user['company'],
            'pincode':user['pincode']})
    else:
        return HttpResponseRedirect('/login/')




def classarm(request):
    if  "userid" in request.session:

        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin']:

            if request.method == 'POST':

                branch_code = request.POST['branch_code']
                stream = request.POST['stream']
                stream_code = request.POST['stream_code']
                room = request.POST['room'].upper()
                dept = request.POST['dept']




                code = generate_general_code()
                staff=tblstaff.objects.get(email=varuser,status=1)
                hh= tbluserprofile.objects.get(email=varuser,status=1)

                pstr= tblplatformstreams.objects.get(stream_code=stream_code)
                bstr = tblbusinessstream.objects.get(branch=user['branch'],stream_alias=stream)

                psection_code= bstr.section.section.section_code
                psec= tblplatformsections.objects.get(section_code=psection_code)

                # bsec = getbusiness_section(user['branch'],stream)
                bsec=tblbusinesssections.objects.get(branch=user['branch'],section=psec)


                psubsection_code= bstr.subsection.subsection.subsection_code
                psubsec= tblplatformsubsections.objects.get(subsection_code=psubsection_code)
                bsubsec=tblbusinesssubsections.objects.get(branch=user['branch'],subsection=psubsec)


                ddd = tblplatformsubjectdept.objects.get(dept = dept)

                h=tblbusinesssubjectdept.objects.get(branch=user['branch'],section=bsec, subsection=bsubsec,
                department = ddd)


                bstroom =tblbusinessstreamrooms.objects.filter(branch=user['branch'],
                    section=bsec,subsection=bsubsec,stream=bstr,department=h, room=room,status=1)

                if bstroom.count() ==0:

                    tblbusinessstreamrooms(branch=user['branch'], streamrooms_code=code,
                        section=bsec,subsection=bsubsec,stream=bstr,room=room,status=1,department=h).save()


                    return HttpResponseRedirect('/setup/class/')

                else:
                    varerr ='Class Already in Set Up'
                return render(request,'setup/classrooms.html',{'form':form,'form2':form2,'class':getdetails,'arm':getarm,'varerr':varerr})

            else:

                form = Classroomform()

                return render(request,'setup/classrooms.html',{
                    'form':form,
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})


        else:

            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getsection(request):

    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                post = request.POST.copy()
                email = post['userid']

                kk = []
                sdic = {}

                staff=tblstaff.objects.get(email=email,status=1)
                hh= tbluserprofile.objects.get(email=email,status=1)

                branch_code=hh.branch.branch_code


                branch= tblbranch.objects.get(branch_code=branch_code)

                seccc= tblsectionmanager.objects.filter(branch=branch, staff=staff,status=1)


                for j in seccc:
                    j = j.section.section.section + ":" + j.section.section.section_code
                    s = {j:j}
                    sdic.update(s)

                klist = sdic.values()
                for p in klist:
                    kk.append(p)
                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                return HttpResponseRedirect('/login/')
        else:
            return HttpResponseRedirect('/login/')
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getsubsection(request):

    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                post = request.POST.copy()
                variables=post['userid']
                email,section,section_code = variables.split(':')#post['userid']

                kk = []
                sdic = {}

                staff=tblstaff.objects.get(email=email,status=1)
                hh= tbluserprofile.objects.get(email=email,status=1)

                branch_code=hh.branch.branch_code
                branch= tblbranch.objects.get(branch_code=branch_code)

                psec=tblplatformsections.objects.get(section_code=section_code)
                bsec=tblbusinesssections.objects.get(branch=branch,section=psec)
                bsubsec= tblbusinesssubsections.objects.filter(branch=branch,section=bsec)



                for j in bsubsec:
                    j = j.subsection.subsection + ":" + j.subsection.subsection_code
                    s = {j:j}
                    sdic.update(s)

                klist = sdic.values()
                for p in klist:
                    kk.append(p)
                return HttpResponse(json.dumps(kk), content_type='application/json')
            else:
                return HttpResponseRedirect('/login/')
        else:
            return HttpResponseRedirect('/login/')
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getstream(request):

    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                post = request.POST.copy()
                variables=post['userid']
                email,subsection,subsection_code = variables.split(':')#post['userid']

                kk = []
                sdic = {}

                staff=tblstaff.objects.get(email=email,status=1)
                hh= tbluserprofile.objects.get(email=email,status=1)

                branch_code=hh.branch.branch_code
                branch= tblbranch.objects.get(branch_code=branch_code)

                psubsec=tblplatformsubsections.objects.get(subsection_code=subsection_code)
                psec_code=psubsec.section.section_code
                psec=tblplatformsections.objects.get(section_code=psec_code)


                bsec=tblbusinesssections.objects.get(branch=branch,section=psec)
                bsubsec= tblbusinesssubsections.objects.get(branch=branch,section=bsec,subsection=psubsec)

                pstr= tblplatformstreams.objects.filter(section=psec,subsection=psubsec)
                bstr =tblbusinessstream.objects.filter(branch=branch,section=bsec,subsection=bsubsec)


                if bstr.count() >0:
                    for j in bstr:
                        j = j.stream_alias + ":" + j.stream.stream_code
                        s = {j:j}
                        sdic.update(s)


                else:

                    for j in pstr:
                        j = '-----' + ":" + '363607677'
                        s = {j:j}
                        sdic.update(s)

                klist = sdic.values()
                for p in klist:
                    kk.append(p)


                return HttpResponse(json.dumps(kk), content_type='application/json')



            else:
                return HttpResponseRedirect('/login/')
        else:
            return HttpResponseRedirect('/login/')
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getdept(request):

    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                email=varuser
                post = request.POST.copy()
                variables=post['userid']
                stream,stream_code, subsection,subsection_code = variables.split(':')#post['userid']

                kk = []
                sdic = {}

                staff=tblstaff.objects.get(email=email,status=1)
                hh= tbluserprofile.objects.get(email=email,status=1)

                branch_code=hh.branch.branch_code
                branch= tblbranch.objects.get(branch_code=branch_code)

                psubsec=tblplatformsubsections.objects.get(subsection_code=subsection_code)
                psec_code=psubsec.section.section_code
                psec=tblplatformsections.objects.get(section_code=psec_code)


                bsec=tblbusinesssections.objects.get(branch=branch,section=psec)
                bsubsec= tblbusinesssubsections.objects.get(branch=branch,section=bsec,subsection=psubsec)

                bstr = tblbusinesssubjectdept.objects.filter(branch= branch,section=bsec,subsection=bsubsec)



                if bstr.count() >0:
                    for j in bstr:
                        kk.append(j.department.dept)

                return HttpResponse(json.dumps(kk), content_type='application/json')



            else:
                return HttpResponseRedirect('/login/')
        else:
            return HttpResponseRedirect('/login/')
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getstreamajax(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if  "userid" in request.session:
            varuser = request.session['userid']
            admin_email=varuser

            user = ratifyuser(varuser)

            if user['admin']:


                if request.method == 'POST':
                    post = request.POST.copy()
                    client = post['userid']

                    dept,stream,stream_code= client.split(':')



                    if  stream == '-----':
                        msg = 'Stream Not set up'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})


                    elif  stream_code == '-----':
                        msg = 'Select a section from the list'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})


                    staff=tblstaff.objects.get(email=admin_email,status=1)
                    hh= tbluserprofile.objects.get(email=admin_email,status=1)

                    branch_code=hh.branch.branch_code
                    branch= tblbranch.objects.get(branch_code=branch_code)

                    pstr= tblplatformstreams.objects.get(stream_code=stream_code)
                    bstr = tblbusinessstream.objects.get(branch=branch,stream_alias=stream)

                    psection_code= bstr.section.section.section_code
                    psec= tblplatformsections.objects.get(section_code=psection_code)
                    bsec=tblbusinesssections.objects.get(branch=branch,section=psec)




                    psubsection_code= bstr.subsection.subsection.subsection_code
                    psubsec= tblplatformsubsections.objects.get(subsection_code=psubsection_code)
                    bsubsec=tblbusinesssubsections.objects.get(branch=branch,subsection=psubsec)

                    psubject= tblplatformsubjectdept.objects.get(dept=dept)


                    h=tblbusinesssubjectdept.objects.get(branch=branch,section=bsec, subsection=bsubsec,
                        department = psubject)



                    trr =tblbusinessstreamrooms.objects.filter(branch=branch,
                        section=bsec,subsection=bsubsec,stream=bstr,department=h)





                    return render(request,'setup/classroom_ajax.html',{'branch_code':branch_code,
                        'pstream':pstr,
                        'sec':trr,
                        'stream_code':stream_code,
                        'stream':stream
                        })



                else:
                    return HttpResponseRedirect('/login/')


            else:
                return HttpResponseRedirect('/login/')

        else:
            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def popstreamajax(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if  "userid" in request.session:
            varuser = request.session['userid']

            user = ratifyuser(varuser)

            if user['admin']:


                if request.method == 'POST':
                    post = request.POST.copy()
                    client = post['userid']
                    # stream = post['stream']

                    dept,stream_code,branch_code, stream= client.split(':')


                    staff=tblstaff.objects.get(email=varuser,status=1)
                    hh= tbluserprofile.objects.get(email=varuser,status=1)

                    branch_code=hh.branch.branch_code
                    branch= tblbranch.objects.get(branch_code=branch_code)

                    pstr= tblplatformstreams.objects.get(stream_code=stream_code)
                    bstr = tblbusinessstream.objects.get(branch=branch,stream_alias=stream)

                    psection_code= bstr.section.section.section_code
                    psec= tblplatformsections.objects.get(section_code=psection_code)
                    bsec=tblbusinesssections.objects.get(branch=branch,section=psec)




                    psubsection_code= bstr.subsection.subsection.subsection_code
                    psubsec= tblplatformsubsections.objects.get(subsection_code=psubsection_code)
                    bsubsec=tblbusinesssubsections.objects.get(branch=branch,subsection=psubsec)

                    psubject= tblplatformsubjectdept.objects.get(dept=dept)


                    h=tblbusinesssubjectdept.objects.get(branch=branch,section=bsec, subsection=bsubsec,
                        department = psubject)


                    bstr =tblbusinessstreamrooms.objects.filter(branch=branch,
                        section=bsec,subsection=bsubsec,stream=bstr,status=1,department=h)





                    ff=[]

                    if bstr.count() ==1 :
                        dd = bstr.get()
                        alias=dd.room
                    else :
                        alias =1
                    s={'stream':pstr.stream, 'alias':alias, 'company':branch}

                    ff.append(s)

                    return render(request,'setup/classroom_ajax2.html',{'branch_code':branch_code,
                        'getdetails':ff,
                        'pstream':pstr,
                        'sec':bstr,
                        'stream_code':stream_code,
                        'stream':stream,
                        'dept':dept
                        })

                else:
                    return HttpResponseRedirect('/login/')


            else:
                return HttpResponseRedirect('/login/')

        else:
            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')


def subject(request):

    if  "userid" in request.session:

        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin']:

            if request.method == 'POST':

                dept_code = request.POST['dept_code']
                dept = request.POST['department']
                category = request.POST['category']
                subject = request.POST['subject'].upper()



                staff=tblstaff.objects.get(email=varuser,status=1)
                hh= tbluserprofile.objects.get(email=varuser,status=1)

                branch_code=hh.branch.branch_code
                branch= tblbranch.objects.get(branch_code=branch_code)


                psubject= tblplatformsubjectdept.objects.get(dept_code=dept_code)

                bsubject = tblbusinesssubjectdept.objects.get(branch=branch,
                    department=psubject)

                bsec_code=bsubject.section.section.section_code
                psec= tblplatformsections.objects.get(section_code=bsec_code)
                bsec= tblbusinesssections.objects.get(branch=branch,section=psec)


                bsubsect_code=bsubject.subsection.subsection.subsection_code
                psubsec= tblplatformsubsections.objects.get(subsection_code=bsubsect_code)
                bsubsec=tblbusinesssubsections.objects.get(branch=branch,section=bsec,subsection=psubsec)





                bstroom =tblbusinesssubject.objects.filter(branch=branch,
                        section=bsec,subsection=bsubsec,
                        subject=subject,
                        category=category,department=bsubject,
                        status=1)

                if bstroom.count() ==0:
                    subject_code=generate_code()

                    tblbusinesssubject(branch=branch,
                        section=bsec,subsection=bsubsec,
                        subject=subject,subject_code=subject_code,
                        category=category,department=bsubject,
                        status=1).save()



                return HttpResponseRedirect('/setup/subject/')


            else:

                form = subjectform()

                return render(request,'setup/mysubject.html',{
                    'form':form,
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})


        else:

            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getdepartment(request):

    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                post = request.POST.copy()
                variables=post['userid']
                email,subsection,subsection_code = variables.split(':')#post['userid']

                kk = []
                sdic = {}

                staff=tblstaff.objects.get(email=email,status=1)
                hh= tbluserprofile.objects.get(email=email,status=1)

                branch_code=hh.branch.branch_code
                branch= tblbranch.objects.get(branch_code=branch_code)

                psubsec=tblplatformsubsections.objects.get(subsection_code=subsection_code)
                psec_code=psubsec.section.section_code
                psec=tblplatformsections.objects.get(section_code=psec_code)


                bsec=tblbusinesssections.objects.get(branch=branch,section=psec)
                bsubsec= tblbusinesssubsections.objects.get(branch=branch,section=bsec,subsection=psubsec)

                # pstr= tblplatformstreams.objects.filter(section=psec,subsection=psubsec)
                bstr =tblbusinessstream.objects.filter(branch=branch,section=bsec,subsection=bsubsec)



                dept = tblplatformsubjectdept.objects.filter(section=psec,
                    status=1,
                    subsection=psubsec)


                d=[]
                for k in dept:
                    vv = tblbusinesssubjectdept.objects.filter(branch=branch,
                        section= bsec,
                        subsection=bsubsec,
                        department =k,
                        status= 1)

                    if vv.count() == 1:
                        vb=vv.get()
                        d.append(vb)


                for j in d:
                    j = j.department.dept + ":" + j.department.dept_code
                    s = {j:j}
                    sdic.update(s)

                klist = sdic.values()
                for p in klist:
                    kk.append(p)
                return HttpResponse(json.dumps(kk), content_type='application/json')


            else:
                return HttpResponseRedirect('/login/')
        else:
            return HttpResponseRedirect('/login/')
    else:
        return HttpResponseRedirect('/login/')



@csrf_exempt
def getdeptajax(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if  "userid" in request.session:
            varuser = request.session['userid']

            user = ratifyuser(varuser)

            if user['admin']:


                if request.method == 'POST':
                    post = request.POST.copy()
                    client = post['userid']

                    sortby,department,dept_code= client.split(':')


                    if  sortby == '':
                        msg = 'how do you want to sort the  results'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})


                    elif  department == '-----':
                        msg = 'Select a location from the list'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})


                    elif  dept_code == '-----':
                        msg = 'Select a section from the list'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})


                    staff=tblstaff.objects.get(email=varuser,status=1)
                    hh= tbluserprofile.objects.get(email=varuser,status=1)

                    branch_code=hh.branch.branch_code
                    branch= tblbranch.objects.get(branch_code=branch_code)

                    pstr= tblplatformsubjectdept.objects.get(dept_code=dept_code)

                    bstr = tblbusinesssubjectdept.objects.get(branch=branch,department=pstr)






                    psection_code= bstr.section.section.section_code
                    psec= tblplatformsections.objects.get(section_code=psection_code)
                    bsec=tblbusinesssections.objects.get(branch=branch,section=psec)




                    psubsection_code= bstr.subsection.subsection.subsection_code
                    psubsec= tblplatformsubsections.objects.get(subsection_code=psubsection_code)
                    bsubsec=tblbusinesssubsections.objects.get(branch=branch,subsection=psubsec)


                    psubject = tblplatformsubjectdept.objects.get(dept = department,section= psec,
                        subsection= psubsec, dept_code = dept_code)



                    if sortby =='deppt':
                        ddd = tblbusinesssubjectdept.objects.filter(branch=branch,department = psubject)
                    elif sortby == 'viewall':
                        ddd = tblbusinesssubjectdept.objects.filter(branch=branch)



                    suball = []
                    for p in ddd:
                        g =tblbusinesssubject.objects.filter(branch=branch,section=bsec,subsection=bsubsec,department=p)

                        sbdic = {'category':p.department.dept,'subject':g}

                        suball.append(sbdic)


                    if bsubsec.subsection.subsection== 'Senior Secondary':

                        return render(request,'setup/mysubject_ajax1.html',{'branch_code':branch_code,
                            'suball':suball,
                            'dept_code':dept_code,
                            'subsection':bsubsec,
                            'department':department
                            })
                    else:

                        return render(request,'setup/mysubject_ajax.html',{'branch_code':branch_code,
                            'suball':suball,
                            'dept_code':dept_code,
                            'subsection':bsubsec,
                            'department':department
                            })


                else:
                    return HttpResponseRedirect('/login/')


            else:
                return HttpResponseRedirect('/login/')

        else:
            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')






def affective(request):

    if  "userid" in request.session:

        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin']:

            if request.method == 'POST':

                dept_code = request.POST['dept_code']
                dept = request.POST['department']
                category = request.POST['category']
                subject = request.POST['subject']



                staff=tblstaff.objects.get(email=varuser,status=1)
                hh= tbluserprofile.objects.get(email=varuser,status=1)

                branch_code=hh.branch.branch_code
                branch= tblbranch.objects.get(branch_code=branch_code)


                psubject= tblplatformsubjectdept.objects.get(dept_code=dept_code)

                bsubject = tblbusinesssubjectdept.objects.get(branch=branch,
                    department=psubject)

                bsec_code=bsubject.section.section.section_code
                psec= tblplatformsections.objects.get(section_code=bsec_code)
                bsec= tblbusinesssections.objects.get(branch=branch,section=psec)


                bsubsect_code=bsubject.subsection.subsection.subsection_code
                psubsec= tblplatformsubsections.objects.get(subsection_code=bsubsect_code)
                bsubsec=tblbusinesssubsections.objects.get(branch=branch,section=bsec,subsection=psubsec)





                bstroom =tblbusinesssubject.objects.filter(branch=branch,
                        section=bsec,subsection=bsubsec,
                        subject=subject,
                        category=category,department=bsubject,
                        status=1)

                if bstroom.count() ==0:
                    subject_code=generate_code()

                    tblbusinesssubject(branch=branch,
                        section=bsec,subsection=bsubsec,
                        subject=subject,subject_code=subject_code,
                        category=category,department=bsubject,
                        status=1).save()



                return HttpResponseRedirect('/setup/subject/')


            else:

                form = affectiveform()

                return render(request,'setup/affective.html',{
                    'form':form,
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})


        else:

            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')





@csrf_exempt
def viewaffecajax(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if  "userid" in request.session:
            varuser = request.session['userid']

            user = ratifyuser(varuser)

            if user['admin']:



                if request.method == 'POST':
                    post = request.POST.copy()
                    client = post['userid']

                    email,section,section_code= client.split(':')



                    if  section == '-----':
                        msg = 'Select a section from the list'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})



                    psec= tblplatformsections.objects.get(section=section)

                    bbb =tblplatformsubsections.objects.filter( section=psec,status= 1 )

                    bsec=tblbusinesssections.objects.get(branch = user['branch'], section=psec)


                    sec = tblbusinessaffective.objects.filter(
                                branch=user['branch'],
                                section=bsec,
                                status = 1 )


                    # schoolname=school.name
                    # addresssss=Address.address


                    return render(request,'platformadministrators/affective1.html',{
                        # 'branch_code':branch_code,
                        'section_code':section_code,
                        # 'school':schoolname,
                        'sec':sec,
                        # 'address':addresssss
                        }
                        )


                else:
                    return HttpResponseRedirect('/login/')


            else:
                return HttpResponseRedirect('/login/')

        else:
            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')



def psychomotoor(request):

    if  "userid" in request.session:

        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin']:

            if request.method == 'POST':

                dept_code = request.POST['dept_code']
                dept = request.POST['department']
                category = request.POST['category']
                subject = request.POST['subject']



                staff=tblstaff.objects.get(email=varuser,status=1)
                hh= tbluserprofile.objects.get(email=varuser,status=1)

                branch_code=hh.branch.branch_code
                branch= tblbranch.objects.get(branch_code=branch_code)


                psubject= tblplatformsubjectdept.objects.get(dept_code=dept_code)

                bsubject = tblbusinesssubjectdept.objects.get(branch=branch,
                    department=psubject)

                bsec_code=bsubject.section.section.section_code
                psec= tblplatformsections.objects.get(section_code=bsec_code)
                bsec= tblbusinesssections.objects.get(branch=branch,section=psec)


                bsubsect_code=bsubject.subsection.subsection.subsection_code
                psubsec= tblplatformsubsections.objects.get(subsection_code=bsubsect_code)
                bsubsec=tblbusinesssubsections.objects.get(branch=branch,section=bsec,subsection=psubsec)





                bstroom =tblbusinesssubject.objects.filter(branch=branch,
                        section=bsec,subsection=bsubsec,
                        subject=subject,
                        category=category,department=bsubject,
                        status=1)

                if bstroom.count() ==0:
                    subject_code=generate_code()

                    tblbusinesssubject(branch=branch,
                        section=bsec,subsection=bsubsec,
                        subject=subject,subject_code=subject_code,
                        category=category,department=bsubject,
                        status=1).save()



                return HttpResponseRedirect('/setup/subject/')


            else:

                form = affectiveform()

                return render(request,'setup/psychomote.html',{
                    'form':form,
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})


        else:

            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def viewpsychoajax(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if  "userid" in request.session:
            varuser = request.session['userid']

            user = ratifyuser(varuser)

            if user['admin']:


                if request.method == 'POST':
                    post = request.POST.copy()
                    client = post['userid']

                    email,section,section_code= client.split(':')


                    if  section == '-----':
                        msg = 'Select a section from the list'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})



                    psec= tblplatformsections.objects.get(section=section)

                    bbb =tblplatformsubsections.objects.filter( section=psec,status= 1 )

                    psec = tblplatformsections.objects.get(section_code=section_code)

                    bsec=tblbusinesssections.objects.get(branch=user['branch'],section=psec)


                    sec = tblbusinesspsychomotive.objects.filter(
                        # platformowner=platformadmin,
                                branch=user['branch'],
                                section=bsec,
                                status = 1 )


                    # schoolname=school.name
                    # addresssss=Address.address


                    return render(request,'platformadministrators/psycho1.html',{
                        # 'branch_code':branch_code,
                        'section_code':section_code,
                        # 'school':schoolname,
                        'sec':sec,
                        # 'address':addresssss
                        })



                else:
                    return HttpResponseRedirect('/login/')


            else:
                return HttpResponseRedirect('/login/')

        else:
            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')





def gradings(request):
    if  "userid" in request.session:

        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin']:
            branch = user['branch']


            if request.method == 'POST':

                domain = request.POST['domain']
                subsection = request.POST['subsection']
                section = request.POST['section']
                remark = (request.POST['remark']).upper()


                psec= tblplatformsections.objects.get(section=section)
                bsec=tblbusinesssections.objects.get(branch=branch,section=psec)


                psubsec= tblplatformsubsections.objects.get(subsection=subsection)
                bsubsec=tblbusinesssubsections.objects.get(branch=branch,subsection=psubsec)



                if domain=='Cognitive':
                    fromm = request.POST['fromm']
                    tto = request.POST['tto']
                    grade = (request.POST['grade']).upper()


                    bstroom =tblcognitivegrade.objects.filter(branch=branch,
                        section=bsec,subsection=bsubsec,start=fromm,end=tto)


                    if bstroom.count() ==0:
                        tblcognitivegrade(branch=branch,
                        section=bsec,subsection=bsubsec,
                        start=fromm,end=tto,grade=grade,remark=remark).save()



                elif domain== 'Affective':
                    vrange = request.POST['vvalue']

                    bstroom =tblaffectivegrade.objects.filter(branch=branch,
                        section=bsec,subsection=bsubsec,vrange=vrange)


                    if bstroom.count() ==0:
                        tblaffectivegrade(branch=branch,
                        section=bsec,subsection=bsubsec,
                        vrange=vrange,remark=remark).save()

                elif domain== 'Psychomotive':
                    vrange = request.POST['vvalue']

                    bstroom =tblpsychomotivegrade.objects.filter(branch=branch,
                        section=bsec,subsection=bsubsec,vrange=vrange)


                    if bstroom.count() ==0:
                        tblpsychomotivegrade(branch=branch,
                        section=bsec,subsection=bsubsec,
                        vrange=vrange,remark=remark).save()

                return HttpResponseRedirect('/setup/grading/')


            else:

                form = gradingform()

                return render(request,'setup/setgrading.html',{
                    'form':form,
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})


        else:

            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def getgradeajax(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if  "userid" in request.session:
            varuser = request.session['userid']

            user = ratifyuser(varuser)

            if user['admin']:


                if request.method == 'POST':
                    post = request.POST.copy()
                    client = post['userid']

                    admin_email,subsection,subsection_code,domain= client.split(':')


                    if  subsection == '-----':
                        msg = 'Select a subsection from the list'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})


                    elif  domain == '-----':
                        msg = 'Select a domain from the list'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})




                    branch = user['branch']
                    psubsec= tblplatformsubsections.objects.get(subsection_code= subsection_code)
                    bsubsec=tblbusinesssubsections.objects.get(branch=branch,subsection=psubsec)

                    bsec2 = bsubsec.section.section.section
                    psec = tblplatformsections.objects.get(section=bsec2)
                    bsec=tblbusinesssections.objects.get(branch=branch,section=psec)



                    if  domain == 'Affective':


                        bstr =tblaffectivegrade.objects.filter(branch=branch,
                            section=bsec,subsection=bsubsec)

                        return render(request,'setup/setgrading_ajax2.html',{
                            'subsection':subsection,
                            'domain':domain,
                            'sec':bstr,
                            'section':bsec2})

                    elif  domain == 'Psychomotive':


                        bstr =tblpsychomotivegrade.objects.filter(branch=branch,
                            section=bsec,subsection=bsubsec)

                        return render(request,'setup/setgrading_ajax3.html',{
                            'subsection':subsection,
                            'domain':domain,
                            'sec':bstr,
                            'section':bsec2})

                    elif domain =='Cognitive':

                        bstr =tblcognitivegrade.objects.filter(branch=branch,
                            section=bsec,subsection=bsubsec)

                        return render(request,'setup/setgrading_ajax4.html',{
                            'subsection':subsection,
                            'domain':domain,
                            'sec':bstr,
                            'section':bsec2})



                else:
                    return HttpResponseRedirect('/login/')


            else:
                return HttpResponseRedirect('/login/')

        else:
            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')





@csrf_exempt
def popgrade(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if  "userid" in request.session:
            varuser = request.session['userid']

            user = ratifyuser(varuser)

            if user['admin']:
                if request.method == 'POST':
                    post = request.POST.copy()
                    client = post['userid']
                    vid,domain = client.split(':')

                    if domain=='Cognitive':
                        bstr =tblcognitivegrade.objects.get(branch=user['branch'],id=vid)
                        return render(request,'setup/setgrading_ajax1.html',{ 'sec':bstr,'domain':domain})

                    elif domain=='Affective':
                        bstr =tblaffectivegrade.objects.get(branch=user['branch'],id=vid)
                        # return render(request,'setup/setgrading_ajax7.html',{ 'sec':bstr,'domain':domain})

                    elif domain=='Psychomotive':
                        bstr =tblpsychomotivegrade.objects.get(branch=user['branch'],id=vid)

                    return render(request,'setup/setgrading_ajax7.html',{ 'sec':bstr,'domain':domain})

            else:
                return HttpResponseRedirect('/welcome/')



        return HttpResponseRedirect('/login/')


def editgrade(request,vid):

    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)
        domain = request.POST['domain']

        if domain =='Cognitive':
            bstr =tblcognitivegrade.objects.get(branch=user['branch'],id=vid)
            startt = request.POST['startt']
            stopp = request.POST['stopp']
            grade=  request.POST['grade'].upper()
            remark =  request.POST['remark'].upper()

            bstr.start=startt
            bstr.end= stopp
            bstr.grade=grade
            bstr.remark=remark
            bstr.save()

        elif domain=='Affective':
            bstr =tblaffectivegrade.objects.get(branch=user['branch'],id=vid)

        elif domain=='Psychomotive':
            bstr =tblpsychomotivegrade.objects.get(branch=user['branch'],id=vid)

        startt = request.POST['startt']
        remark =  request.POST['remark'].upper()

        bstr.vrange=startt
        bstr.remark=remark
        bstr.save()


        return HttpResponseRedirect('/setup/grading/')


    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def popsetgrade(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if  "userid" in request.session:
            varuser = request.session['userid']

            user = ratifyuser(varuser)

            if user['admin']:

                if request.method == 'POST':
                    post = request.POST.copy()
                    client = post['userid']
                    subsection,domain,section= client.split(':')

                    if domain == 'Cognitive':

                        return render(request,'setup/setgrading_ajax.html',
                            { 'domain':domain,'subsection':subsection,'section':section})

                    elif domain=='Affective':
                        return render(request,'setup/setgrading_ajax5.html',
                            { 'domain':domain,'subsection':subsection,'section':section})


                    elif domain=='Psychomotive':
                        return render(request,'setup/setgrading_ajax6.html',
                            { 'domain':domain,'subsection':subsection,'section':section})

            else:
                return HttpResponseRedirect('/welcome/')
        return HttpResponseRedirect('/login/')

def addarm(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = varuser)

        getdetails = Class.objects.all().order_by('klass')
        getarm = Arm.objects.all().order_by('arm')


        if request.method == 'POST':
            form2 = myarmform(request.POST) # A form bound to the POST data
            if form2.is_valid():
                arm = form2.cleaned_data['arm']
                klass = form2.cleaned_data['klass']

                kls =  Class.objects.get(klass=klass)

                if Arm.objects.filter(klass = kls, arm = arm.upper()).count() == 0:

                    try:
                        savecon = Arm(klass=kls, arm = arm.upper())
                        savecon.save()

                    except:
                        r=0

                    return HttpResponseRedirect('/setup/arm/')
                else:
                    varerr = 'Arm in Existence'
                    return render(request,'setup/arm.html',{'form2':form2,'class':getdetails,'arm':getarm,'varerr':varerr})

        else:

            form2 = ClassForm2()

        return render(request,'setup/arm.html',{'form2':form2,'varuser':varuser})
    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def myclassroom(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']

                kls =  Class.objects.get(klass=acccode)
                aarm = Arm.objects.filter(klass=kls)

                return render(request,'setup/classroom.html',{'getdetails':aarm,'klass':acccode})


            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')




def deleteclasscode(request,invid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        getdetails = Class.objects.get(id = invid)
        k = getdetails.klass
        if Student.objects.filter(admitted_class = k ).count() == 0 :
            seldata = Class.objects.get(id = invid)
            seldata.delete()
            return HttpResponseRedirect('/setup/class/')
        else:
            varerr = 'Students already in this class'
            form = ClassForm()
            form2 = ArmForm()
            getdetails = Class.objects.all().order_by('klass')
            getarm = Arm.objects.all().order_by('arm')
            return render(request,'setup/class_and_arm.html',{'form':form,'form2':form2,'class':getdetails,'arm':getarm,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')



def deletearmcode(request,invid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        getdetails = Arm.objects.get(id = invid)
        k = getdetails.arm
        if Student.objects.filter(admitted_arm = k ).count() == 0 :
            seldata = Arm.objects.get(id = invid)
            seldata.delete()
            return HttpResponseRedirect('/setup/arm/')
        else:
            varerr = 'Students already in this Arm'
            form = ClassForm()
            form2 = ArmForm()
            getdetails = Class.objects.all().order_by('klass')
            getarm = Arm.objects.all().order_by('arm')
            return render(request,'setup/arm.html',{'form':form,'form2':form2,'class':getdetails,'arm':getarm,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')


def changeemail(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user=ratifyuser(varuser)



        if request.method=='POST':
            old_email =request.POST['old_email']
            new_email = request.POST['new_email']

            stf = tblstaff.objects.filter(email=old_email,status=1)

            if stf.count() == 1:
                stf=stf.get()

                stf.email=new_email
                stf.save()

            uuser = tbluserprofile.objects.filter(email = old_email)
            if uuser.count() ==1:
                uuser=uuser.get()
                uuser.email=new_email
                uuser.save()


            # sign out the owner of the email, send you email
            return HttpResponseRedirect('/login/')

            msg= 'succesful'

            return render(request,'platformadministrators/selectloan.html',{'msg':msg})
        else:



            return render(request,'setup/changeemail.html',{
                'varuser':user['varuser'],
                'company':user['company'],
                'pincode':user['pincode']})


    else:
        return HttpResponseRedirect('/login/')



def subjecttt(request):
    if  "userid" in request.session:
         varuser = request.session['userid']
         user = tbluserprofile.objects.get(email = varuser)
         uenter = user.setup
         if uenter is False :
            return HttpResponseRedirect('/unauthorised/')
         sublist = ['KG','Nursery','PRY','JS','Art','Science','Commercial','Science/Math','Technology']
         suball = []
         for p in sublist:
             subcat = Subject.objects.filter(category = p).order_by('subject')  #num is a count of similar entries in the db
             sbdic = {'category':p,'subject':subcat}
             suball.append(sbdic)
         varerr =''

         if request.method == 'POST':
            form = susesyform(request.POST) # A form bound to the POSTED data

            if form.is_valid():
                category = form.cleaned_data['category']
                group = form.cleaned_data['group']
                subj = form.cleaned_data['subject']


                subj = subj.upper()
                if Subject.objects.filter(subject=subj, category=category):
                    varerr = 'This Subject Already Exists!'
                    return render(request,'setup/subjects1.html',{'form':form,'varerr':varerr})
                vcount = Subject.objects.filter(category=category).count()
                vcount1 = vcount + 1
                   #print vcount,vcount1
                savecon = Subject(status= 'INACTIVE',
                    category = category,
                    category2 = group,
                    subject = subj,
                    ca = 40,exam = 60,num = vcount1)
                savecon.save()
                return HttpResponseRedirect('/setup/subject/')

         else:
            form = susesyform()
         return render(request,'setup/subjects1.html',{'varuser':varuser,'form':form,'suball':suball,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')





def subjectgroup(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = varuser)
        uenter = user.setup
        getdetails = Subject_group.objects.all().order_by('subject_group')
        getarm = Subject_group.objects.all().order_by('subject_group')
        if uenter is False :
           return HttpResponseRedirect('/unauthorised/')
        varerr =''
        form = subject_groupForm()
        if request.method == 'POST':
            form = subject_groupForm(request.POST) # A form bound to the POST data
            if form.is_valid():
                subgroup = form.cleaned_data['subject_group']
                if Subject_group.objects.filter(subject_group = subgroup.upper()).count() == 0:
                   savecon = Subject_group(subject_group = subgroup.upper())
                   savecon.save()
                   return HttpResponseRedirect('/setup/subject_group/')
                else:
                    varerr = 'Arm in Existence'
                    return render(request,'setup/subject_group.html',{'form':form,'form2':form2,'class':getdetails,'arm':getarm,'varerr':varerr})

        else:
            form = subject_groupForm()

        return render(request,'setup/subject_group.html',{'form':form,'varuser':varuser,'class':getdetails,'arm':getarm})
    else:
        return HttpResponseRedirect('/login/')


def deletesubjectgroupcode(request,invid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        getdetails = Subject_group.objects.get(id = invid)
        k = getdetails.subject_group
        if SubjectScore.objects.filter(subject_group = k ).count() == 0 :
            seldata = Subject_group.objects.get(id = invid)
            seldata.delete()
            return HttpResponseRedirect('/setup/subject_group/')
        else:
            varerr = 'Students already have this group'
            form = subject_groupForm()
            getarm = Subject_group.objects.all().order_by('id')
            return render(request,'setup/subject_group.html',{'form':form,'arm':getarm,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')

def house_ori(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)

        if user['admin']:

            # uenter = user.setup
            # if uenter is False :

            varerr =''
            # getdetails = tblhouse.objects.all().order_by('house')
            if request.method == 'POST':




                form = HouseForm(request.POST) # A form bound to the POST data
                if form.is_valid():
                    house = form.cleaned_data['house']
                    house = house.upper()
                    if House.objects.filter(house=house):
                        varerr = 'This House Already Exists!'
                        return render(request,'setup/schoolhouse.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
                    savecon = House(house = house)
                    savecon.save()
                    return HttpResponseRedirect('/setup/schoolhouse/')







            else:
                form = 3
            return render(request,'setup/schoolhouse.html',{
                'varuser':varuser,
                # 'form':form,
                # 'getdetails':getdetails,
                'varerr':varerr})
        else:
            return HttpResponseRedirect('/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')



def house_asis(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)

        if user['admin']:

            if request.method == 'POSTd':
            #row =""
                succ =""

                admitted_session='2025/2026'
                parent='sss@gmail.com'
                house='Pink'
                birth_date=date(2012,4,18)
                address='Lagos'



                subdept= tblplatformsubjectdept.objects.all()
                platsec= tblplatformsections.objects.all()

                bistream = tblbusinessstream.objects.filter(branch= user['branch'])

                plsubsec=tblplatformsubsections.objects.all()

                bisec= tblbusinesssections.objects.filter(branch=user['branch'])

                bisubsec= tblbusinesssubsections.objects.filter(branch=user['branch'])

                bisdept= tblbusinesssubjectdept.objects.filter(branch= user['branch'])


                bsubjects = tblbusinesssubject.objects.filter(branch=user['branch'])

                streamrommm = tblbusinessstreamrooms.objects.filter(branch=user['branch'])

                ree= tblStudentAcademicRecord.objects.filter(branch=user['branch'])

                ppp1=tblbusinessassessment.objects.filter(branch= user['branch'])

                sjj = tblsubjectScores.objects.filter(branch= user['branch'])


                aff_dom1 = tblbusinessaffective.objects.filter(branch=user['branch'])

                af1 = AffectiveSkill.objects.filter(branch=user['branch'])

                dc2 = tblbusinesspsychomotive.objects.filter(branch=user['branch'],status = 1 )

                psy_data2 = PsychomotorSkill.objects.filter(branch=user['branch'])


                par = tblparents.objects.get(e_mail=parent)

                sssp = tblstudents.objects.filter(branch=user['branch'],
                    parent = par, admitted_session = admitted_session)

                if request.FILES['student_excel']:

                    input_excel = request.FILES['student_excel']
                    book = xlrd.open_workbook(file_contents=input_excel.read())
                    sheet = book.sheet_by_index(0)

                    num = []
                    for row_idx in range(sheet.nrows):
                        row = sheet.row_values(row_idx)

                        admissionno=row[3]

                        sst=sssp.filter(admissionno=admissionno)

                        if sst.count()==0:
                            tblstudents(branch=user['branch'],
                                parent = par,
                                surname = row[0],
                                firstname = row[1],
                                othername = row[2],
                                address = address,
                                gender=row[7],
                                admitted_session = admitted_session,
                                birth_date= birth_date,
                                admissionno = admissionno,
                                studentpicture = row[6],
                                house=house,gone=0).save()


                        student=sst.get(admissionno=admissionno)


                        klass = row[4][0]

                        admitted_class= row[4]

                        admitted_arm = row[5]
                        if klass =='J':
                            subclass='JS'
                        else:
                            subclass= row[5]


                        sdept= subdept.get(dept = subclass)

                        psec=sdept.section.section
                        psec= platsec.get(section=psec)


                        bstream = bistream.get(stream_alias = admitted_class)



                        psubsec = sdept.subsection.subsection
                        psubsec=plsubsec.get(subsection=psubsec)


                        bsec= bisec.get(branch=user['branch'],section= psec)


                        bsubsec= bisubsec.get(section=bsec,  subsection= psubsec)



                        bdept=bisdept.get(department = sdept, section=bsec, subsection=bsubsec)


                        subjects =bsubjects.filter(section=bsec, subsection=bsubsec,department=bdept, category='Compulsory', status= 1)

                        streamrom =streamrommm.get(branch=user['branch'],room = admitted_arm,stream=bstream)


                        today = datetime.datetime.now()
                        tm = today.month

                        if tm == 9 or tm == 10 or tm == 11 or tm == 12:
                            terms=['First','Second','Third']


                        if tm == 1 or tm == 2 or tm == 3 or tm == 4:
                            terms=['Second','Third']


                        if tm == 5 or tm == 6 or tm == 7 or tm == 8:
                            terms=['Third']


                        for term in terms:
                            re= ree.filter(student=student,
                                    admitted_session=admitted_session,
                                    term=term,
                                    admitted_class=admitted_class,
                                    admitted_arm=admitted_arm)

                            if re.count()==0:
                                tblStudentAcademicRecord(student = student, branch=user['branch'],
                                  admitted_session = admitted_session, term =term ,
                                  admitted_class=admitted_class, admitted_arm=admitted_arm,
                                  dayboarding='day', subclass =subclass,gone=0).save()


                            re = re.get(term=term)


                            mm={}
                            ee={}
                            aff={}
                            psy={}

                            ppp=ppp1.filter(branch= user['branch'],section= bsec)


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
                                sj =sjj.filter(academic_rec =re,subject = sbj)

                                if sj.count() == 0 :
                                    tblsubjectScores(academic_rec =re,subject = sbj, branch=user['branch'],
                                      classroom = streamrom ,   midterm_data = mm,   endterm_data = ee).save()



                            aff_dom =aff_dom1.filter(branch=user['branch'],section=bsec,status = 1 )

                            bn=0
                            for j in aff_dom:
                                affective = j.affective#f"affective_{bn}"
                                dx= { affective:0}
                                aff.update(dx)

                                bn+=1


                            af =af1.filter(academic_rec = re)
                            if af.count() == 0 :
                                AffectiveSkill(academic_rec=re, branch=user['branch'],affective_data=aff).save()



                            dc =dc2.filter(branch=user['branch'],section=bsec, status = 1 )


                            bn=0
                            for j in dc:
                                psycho = j.psychomotive
                                sdx= { psycho:0}
                                psy.update(sdx)

                                bn+=1


                            psy_data =psy_data2.filter(academic_rec = re)
                            if psy_data.count() ==0:
                                 PsychomotorSkill(academic_rec = re, branch=user['branch'],psycho_data=psy).save()


                    succ = "Record Uploaded !!!"
                    return HttpResponseRedirect('/admissions/success/')


                else:
                    succ = "No file selected !!!"
                    return render(request,'setup/upload.html',{'succ':succ})





            else:
                form = 3
            return render(request,'setup/schoolhouse.html',{'varuser':user['varuser'],
                        'company':user['company'],
                        'pincode':user['pincode']})



        else:
            return HttpResponseRedirect('/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')



def house(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = ratifyuser(varuser)

        if user['admin']:
            # admitted_session='2025/2026'
            # tblstudents.objects.all().delete()
            # tblStudentAcademicRecord.objects.all().delete()
            # tblsubjectScores.objects.all().delete()
            # AffectiveSkill.objects.all().delete()
            # PsychomotorSkill.objects.all().delete()
            # return render(request,'platformadministrators/selectloan.html',{'msg':'g'})

            varerr =''
            # getdetails = tblhouse.objects.all().order_by('house')

            if request.method == 'POST':
                succ =""

                admitted_session='2025/2026'
                parent='sss@gmail.com'
                house='Pink'
                birth_date=date(2012,4,18)
                address='Lagos'



                subdept= tblplatformsubjectdept.objects.all()
                platsec= tblplatformsections.objects.all()

                bistream = tblbusinessstream.objects.filter(branch= user['branch'])

                plsubsec=tblplatformsubsections.objects.all()

                bisec= tblbusinesssections.objects.filter(branch=user['branch'])

                bisubsec= tblbusinesssubsections.objects.filter(branch=user['branch'])

                bisdept= tblbusinesssubjectdept.objects.filter(branch= user['branch'])


                bsubjects = tblbusinesssubject.objects.filter(branch=user['branch'])

                streamrommm = tblbusinessstreamrooms.objects.filter(branch=user['branch'])

                ree= tblStudentAcademicRecord.objects.filter(branch=user['branch'],admitted_session=admitted_session)

                ppp1=tblbusinessassessment.objects.filter(branch= user['branch'])

                sjj = tblsubjectScores.objects.filter(branch= user['branch'])


                aff_dom1 = tblbusinessaffective.objects.filter(branch=user['branch'])

                af1 = AffectiveSkill.objects.filter(branch=user['branch'])

                dc2 = tblbusinesspsychomotive.objects.filter(branch=user['branch'],status = 1 )

                psy_data2 = PsychomotorSkill.objects.filter(branch=user['branch'])


                par = tblparents.objects.get(e_mail=parent)

                sssp = tblstudents.objects.filter(branch=user['branch'],
                    parent = par, admitted_session = admitted_session)

                if request.FILES['student_excel']:

                    input_excel = request.FILES['student_excel']
                    book = xlrd.open_workbook(file_contents=input_excel.read())
                    sheet = book.sheet_by_index(0)

                    num = []
                    for row_idx in range(sheet.nrows):
                        row = sheet.row_values(row_idx)

                        admissionno=row[3]

                        admitted_class= row[4]



                        if admitted_class == 'SS 3':
                            continue

                        sst=sssp.filter(admissionno=admissionno)

                        if sst.count()==0:
                            tblstudents(branch=user['branch'],
                                parent = par,
                                surname = row[0],
                                firstname = row[1],
                                othername = row[2],
                                address = address,
                                gender=row[7],
                                admitted_session = admitted_session,
                                birth_date= birth_date,
                                admissionno = admissionno,
                                studentpicture = row[6],
                                house=house,gone=0).save()


                        student=sst.get(admissionno=admissionno)


                        klass = row[4][0]




                        if admitted_class == 'JS 1':
                            admitted_class1= 'JS 2'

                        elif admitted_class == 'JS 2':
                            admitted_class1= 'JS 3'


                        elif admitted_class == 'SS 1':
                            admitted_class1 = 'SS 2'

                        elif admitted_class == 'SS 2':
                            admitted_class1 = 'SS 3'


                        if admitted_class == 'JS 3':
                            admitted_arm = 'SCIENCE'
                            subclass='SCIENCE'
                            admitted_class1= 'SS 1'

                        else:
                            admitted_arm = row[5]
                            if klass =='J':
                                subclass='JS'
                            else:
                                subclass= row[5]


                        # g=f"{admitted_class1} , {admitted_arm}"

                        # return render(request,'platformadministrators/selectloan.html',{'msg':g})



                        sdept= subdept.get(dept = subclass)


                        psec=sdept.section.section
                        psec= platsec.get(section=psec)


                        bstream = bistream.get(stream_alias = admitted_class1)



                        psubsec = sdept.subsection.subsection
                        psubsec=plsubsec.get(subsection=psubsec)


                        bsec= bisec.get(branch=user['branch'],section= psec)


                        bsubsec= bisubsec.get(section=bsec,  subsection= psubsec)



                        bdept=bisdept.get(department = sdept, section=bsec, subsection=bsubsec)


                        subjects =bsubjects.filter(section=bsec, subsection=bsubsec,department=bdept, category='Compulsory', status= 1)


                        # try:
                        streamrom =streamrommm.get(branch=user['branch'],room = admitted_arm,stream=bstream)
                        # except:
                        #     d=f"subclass {subclass}, klass {admitted_class}, arm {admitted_arm} adm {admissionno}"
                        #     return render(request,'platformadministrators/selectloan.html',{'msg':d})

                        today = datetime.datetime.now()
                        tm = today.month

                        if tm == 9 or tm == 10 or tm == 11 or tm == 12:
                            terms=['First','Second','Third']


                        if tm == 1 or tm == 2 or tm == 3 or tm == 4:
                            terms=['Second','Third']


                        if tm == 5 or tm == 6 or tm == 7 or tm == 8:
                            terms=['Third']


                        for term in terms:
                            re= ree.filter(student=student,
                                    admitted_session=admitted_session,
                                    term=term,
                                    admitted_class=admitted_class1,
                                    admitted_arm=admitted_arm,subclass =subclass,gone=0)

                            if re.count()==0:
                                tblStudentAcademicRecord(student = student, branch=user['branch'],
                                  admitted_session = admitted_session, term =term ,
                                  admitted_class=admitted_class1, admitted_arm=admitted_arm,
                                  dayboarding='day', subclass =subclass,gone=0).save()



                            # re = re.get(term=term)

                            try:
                                re = re.get(term=term)
                            except:
                                d=f"{subclass} and {admitted_class} and {admitted_arm} and {admissionno}"
                                return render(request,'platformadministrators/selectloan.html',{'msg':d})



                            mm={}
                            ee={}
                            aff={}
                            psy={}

                            ppp=ppp1.filter(branch= user['branch'],section= bsec)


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
                                sj =sjj.filter(academic_rec =re,subject = sbj)

                                if sj.count() == 0 :
                                    tblsubjectScores(academic_rec =re,subject = sbj, branch=user['branch'],
                                      classroom = streamrom ,   midterm_data = mm,   endterm_data = ee).save()



                            aff_dom =aff_dom1.filter(branch=user['branch'],section=bsec,status = 1 )

                            bn=0
                            for j in aff_dom:
                                affective = j.affective#f"affective_{bn}"
                                dx= { affective:0}
                                aff.update(dx)

                                bn+=1


                            af =af1.filter(academic_rec = re)
                            if af.count() == 0 :
                                AffectiveSkill(academic_rec=re, branch=user['branch'],affective_data=aff).save()



                            dc =dc2.filter(branch=user['branch'],section=bsec, status = 1 )


                            bn=0
                            for j in dc:
                                psycho = j.psychomotive
                                sdx= { psycho:0}
                                psy.update(sdx)

                                bn+=1


                            psy_data =psy_data2.filter(academic_rec = re)
                            if psy_data.count() ==0:
                                 PsychomotorSkill(academic_rec = re, branch=user['branch'],psycho_data=psy).save()


                    succ = "Record Uploaded !!!"
                    return HttpResponseRedirect('/admissions/success/')


                else:
                    succ = "No file selected !!!"
                    return render(request,'setup/upload.html',{'succ':succ})





            else:
                form = 3
            return render(request,'setup/schoolhouse.html',{'varuser':user['varuser'],
                        'company':user['company'],
                        'pincode':user['pincode']})



        else:
            return HttpResponseRedirect('/unauthorised/')
    else:
        return HttpResponseRedirect('/login/')


def uploadlocalgovt(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = varuser)
        # uenter = user.editregistration
        # if uenter == False :
        #     return HttpResponseRedirect('/unauthorised/')
        varerr =''
        succ ="Select file"


        if request.method == 'POST':
            #row =""
            succ =""

            llgg = tblplatformlga.objects.all().count()

            if llgg == 0:

                if request.FILES['input_excel']:

                    input_excel=request.FILES['input_excel']
                    num = []
                    rows = "testing"
                    book = xlrd.open_workbook(file_contents=input_excel.read())
                    sheet = book.sheet_by_index(0)
                    for row_no in range(0, sheet.nrows):
                        rows = sheet.row_values(row_no)
                        num.append(rows)
                        #num = raw_str.split(",")
                    ncount = len(num)
                    # print raw_str
                    try:
                        for k in num:
                            j1 = k[0]
                            j2 = k[1]
                            savecon = tblplatformlga (state = j1,lga = j2)
                            savecon.save()
                        succ = "Record Uploaded !!!"
                        return render(request,'setup/upload.html',{'succ':succ})
                    except:
                        succ ="Uploading Error "
                    return render(request,'setup/upload.html',{'succ':succ})


            succ = "No file selected !!!"
            return render(request,'setup/upload.html',{'succ':succ})


        else:
            return render(request,'setup/upload.html', {'succ':succ})
    else:
        return HttpResponseRedirect('/login/')
# uploadlocal = staff_member_required(uploadlocal)






def uploadlocal(request):
    succ =""
    if request.method == 'POST':
        #row =""
        succ =""
        form = XlsInputForm(request.POST, request.FILES)
        if form.is_valid():
            input_excel = request.FILES['input_excel']
            num = []
            rows = "testing"
            book = xlrd.open_workbook(file_contents=input_excel.read())
            sheet = book.sheet_by_index(0)
            for row_no in range(0, sheet.nrows):
                rows = sheet.row_values(row_no)
                num.append(rows)
                #num = raw_str.split(",")
            ncount = len(num)
            # print raw_str
            try:
                for k in num:
                    j1 = k[0]
                    j2 = k[1]
                    savecon = LGA (state = j1,lga = j2)
                    savecon.save()
                succ = "Record Uploaded !!!"
                return render(request,'upload/upload.htm',{'form': form,'succ':succ})
            except:
                succ ="Uploading Error "
            return render(request,'upload/upload.htm',{'form': form,'succ':succ})

    else:
        form = XlsInputForm()
    return render(request,'upload/upload.htm', {'form': form,'succ':succ})
uploadlocal = staff_member_required(uploadlocal)



def deletehousecode(request,invid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        getdetails = House.objects.get(id = invid)
        k = getdetails.house
        if Student.objects.filter(house = k ).count() == 0 :
            seldata = House.objects.get(id = invid)
            seldata.delete()
            return HttpResponseRedirect('/setup/schoolhouse/')
        else:
            varerr = 'Students already given this house'
            getdetails = House.objects.all().order_by('house')
            form = HouseForm()
            return render(request,'setup/schoolhouse.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
    else:
        return HttpResponseRedirect('/login/')


def department(request):
    if  "userid" in request.session:
        varuser = request.session['userid']
        user = tbluserprofile.objects.get(email = varuser)
        uenter = user.setup
        if uenter is False :
            return HttpResponseRedirect('/unauthorised/')
        varerr =''
        getdetails = Department.objects.all().order_by('department')
        if request.method == 'POST':
            form = DepartmentForm(request.POST) # A form bound to the POST data
            if form.is_valid():
                department = form.cleaned_data['department']
                department = department.upper()
                if Department.objects.filter(department=department):
                    varerr = 'This Department Already Exists!'
                    return render(request,'setup/department_and_roles.html',{'form':form,'varerr':varerr,'getdetails':getdetails})
                savecon = Department(department = department)
                savecon.save()
                return HttpResponseRedirect('/setup/departmentsandroles/')
        else:
            form = DepartmentForm()
        return render(request,'setup/department_and_roles.html',{'form':form,'getdetails':getdetails,'varerr':varerr})
    else:
        return HttpResponseRedirect('/login/')





@csrf_exempt
def getsubject_or(request):
    if  "userid" in request.session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if request.method == 'POST':
                varuser = request.session['userid']
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails =  Subject.objects.get(id = acccode)
                subjectlist = Subject.objects.all().order_by('num')
                fs = {}
                for k in subjectlist:
                    l = {k.category2:k.category2}
                    fs.update(l)
                nlist = fs.keys()
                return render(request,'setup/getsubject.html',{'varuser':varuser,'subjectlist':nlist,'varerr':varerr,'getdetails':getdetails})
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
                varerr =""
                post = request.POST.copy()
                acccode = post['userid']
                getdetails =  tblbusinesssubject.objects.get(subject_code = acccode)#.delete()

                subjectlist = tblbusinesssubject.objects.all()#.order_by('num')
                fs = {}
                for k in subjectlist:
                    l = {k.category:k.category}
                    fs.update(l)
                nlist = fs.keys()
                return render(request,'setup/getsubjectA.html',{'varuser':varuser,'subjectlist':nlist,'varerr':varerr,'getdetails':getdetails})
            else:
                gdata = ""
                return render(request,'index.html',{'gdata':gdata})
        else:
            gdata = ""
            return render(request,'getlg.htm',{'gdata':gdata})
    else:
        return HttpResponseRedirect('/login/')

#######UPDATE SUBJECT BUTTON ON edit subject dialog box in setup subject******************

def editsubject_ori(request,invid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        if request.method == 'POST':
            sub = request.POST['subject']
            gid = request.POST['hcode']
            klass = request.POST['class']
            ca = request.POST['ca']
            exam = request.POST['exam']
            cate = request.POST['subjectlist']
            if ca == "" or exam == "" or klass == "" or "" :
                return HttpResponseRedirect('/setup/subject/')
            getdetails = Subject.objects.get(id = invid)
            if Subject.objects.filter(category = klass, subject = sub).exclude(id = invid).count() == 0:
                getdetails.category2 = cate
                getdetails.save()
                SubjectScore.objects.filter(session = currse,subject = gid).update(subject = sub)
                subjectteacher.objects.filter(subject = gid).update(subject = sub)
                return HttpResponseRedirect('/setup/subject/')
            else:
                return HttpResponseRedirect('/setup/subject/')

        else:
            return HttpResponseRedirect('/setup/subject/')
    else:
        return HttpResponseRedirect('/login/')


def editsubject(request,invid):
    varerr =""
    if  "userid" in request.session:
        varuser = request.session['userid']
        varerr =""
        if request.method == 'POST':
            sub = request.POST['subject'].upper()

            if sub != "":

                getdetails = tblbusinesssubject.objects.get(subject_code = invid)
                getdetails.subject=sub
                getdetails.save()

            # if tblbusinesssubject.objects.filter(category = klass, subject = sub).exclude(id = invid).count() == 0:
            #     getdetails.category2 = cate
            #     getdetails.save()
            #     SubjectScore.objects.filter(session = currse,subject = gid).update(subject = sub)
            #     subjectteacher.objects.filter(subject = gid).update(subject = sub)

                return HttpResponseRedirect('/setup/subject/')
            else:
                return HttpResponseRedirect('/setup/subject/')

        else:
            return HttpResponseRedirect('/setup/subject/')
    else:
        return HttpResponseRedirect('/login/')




def setassessment(request):

    if  "userid" in request.session:

        varuser = request.session['userid']

        user = ratifyuser(varuser)

        if user['admin']:

            if request.method == 'POST':

                score = request.POST['score']

                reportsheet = request.POST['reportsheet']
                psec_code = request.POST['section_code']


                psec= tblplatformsections.objects.get(section_code=psec_code)

                bsec= tblbusinesssections.objects.get(branch=user['branch'],section=psec)


                sss = tblassesmentout.objects.filter(branch=user['branch'],section=bsec,reportsheet=reportsheet)

                if sss.count() == 0:
                    tblassesmentout(branch=user['branch'],section=bsec,score=score,reportsheet=reportsheet).save()



                return HttpResponseRedirect('/setup/assessment/')


            else:

                form = subjectform()

                return render(request,'setup/assessment.html',{
                    'form':form,
                    'varuser':user['varuser'],
                    'company':user['company'],
                    'pincode':user['pincode']})


        else:

            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')


@csrf_exempt
def viewgetassessmentajax(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if  "userid" in request.session:
            varuser = request.session['userid']

            user = ratifyuser(varuser)

            if user['admin']:


                if request.method == 'POST':
                    post = request.POST.copy()
                    client = post['userid']

                    email,section,section_code, reporttype= client.split(':')


                    if  section == '-----':
                        msg = 'Select a section from the list'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})

                    if reporttype == '-----':
                        msg = 'Select a reportsheet from the list'
                        return render(request,'platformadministrators/selectloan.html',{'msg':msg})


                    psec= tblplatformsections.objects.get(section=section)

                    bsec=tblbusinesssections.objects.get(branch=user['branch'],section=psec)


                    ass = tblassesmentout.objects.filter(branch=user['branch'],section=bsec,reportsheet=reporttype)


                    return render(request,'setup/assessment1.html',{'section_code':section_code, 'sec':ass, 'reportsheet':reporttype})

                else:
                    return HttpResponseRedirect('/login/')

            else:
                return HttpResponseRedirect('/login/')

        else:
            return HttpResponseRedirect('/login/')

    else:
        return HttpResponseRedirect('/login/')





def uploadaccsubgrp(request):
    succ =""
    if request.method == 'POST':
        #row =""
        succ =""
        form = XlsInputForm(request.POST, request.FILES)
        if form.is_valid():
            input_excel = request.FILES['input_excel']
            num = []
            rows = "testing"
            book = xlrd.open_workbook(file_contents=input_excel.read())
            sheet = book.sheet_by_index(0)
            for row_no in range(0, sheet.nrows):
                rows = sheet.row_values(row_no)
                num.append(rows)
                #num = raw_str.split(",")
            ncount = len(num)
            # print raw_str
            try:
                from ruffwal.rsetup.models import tblsubgroup
                for k in num:
                    j1 = k[0]#groupcode
                    j2 = k[1]#group name
                    j3 = k[2]#subcode
                    j4 = k[3]#sub name
                    j5 = k[4]#user id
                    savecon = tblsubgroup(groupname = str(j2),groupcode = str(j1),subgroupname =j4,subgroupcode = str(j3),userid = j5)
                    savecon.save()
                succ = "Record Uploaded !!!"
                return render(request,'upload/upload.htm',{'form': form,'succ':succ})
            except:
                succ ="Uploading Error "
            return render(request,'upload/upload.htm',{'form': form,'succ':succ})
    else:
        form = XlsInputForm()
    return render(request,'upload/upload.htm', {'form': form,'succ':succ})
uploadaccsubgrp = staff_member_required(uploadaccsubgrp)

def uploadacc(request):
    succ =""
    if request.method == 'POST':
        #row =""
        succ =""
        form = XlsInputForm(request.POST, request.FILES)
        if form.is_valid():
            input_excel = request.FILES['input_excel']
            num = []
            rows = "testing"
            book = xlrd.open_workbook(file_contents=input_excel.read())
            sheet = book.sheet_by_index(0)
            for row_no in range(0, sheet.nrows):
                rows = sheet.row_values(row_no)
                num.append(rows)
                #num = raw_str.split(",")
            ncount = len(num)
            # print raw_str
            try:
                from ruffwal.rsetup.models import tblaccount,tblsubgroup
                for k in num:
                    j1 = k[0]#accname
                    j2 = k[1]#acccode
                    j3 = k[2]#datecreated
                    j4 = k[3]#lasttrandate
                    j5 = k[4]#userid
                    j6 = k[5]#accbal
                    j7 = k[6]#accstatus
                    j8 = k[7]#groupname
                    j9 = k[8]#subgroupname
                    j10 = k[9]#recreport
                    j6_as_date = datetime.date(*xlrd.xldate_as_tuple(j3, 0)[:3])
                    j17_as_date = datetime.date(*xlrd.xldate_as_tuple(j4, 0)[:3])
                    #print 'Datecreated ',j6_as_date,'Last trans date',j17_as_date
                    grc = tblsubgroup.objects.filter(groupname = j8)
                    subname = tblsubgroup.objects.filter(subgroupname = j9)
                    groupcode = ''
                    subgroupcode = ''
                    for j in grc:
                        groupcode =j.groupcode
                    for n in subname:
                        subgroupcode = n.subgroupcode

                    savecon = tblaccount(accname = j1,acccode = j2,accbal =j6,groupname = j8,groupcode = groupcode,datecreated = j6_as_date,subgroupname =j9,subgroupcode =subgroupcode,userid = j5,accstatus = j7,recreport = j10,lasttrandate = j17_as_date)
                    savecon.save()
                succ = "Record Uploaded !!!"
                return render(request,'upload/upload.htm',{'form': form,'succ':succ})
            except:
                succ ="Uploading Error "
            return render(request,'upload/upload.htm',{'form': form,'succ':succ})
    else:
        form = XlsInputForm()
    return render(request,'upload/upload.htm', {'form': form,'succ':succ})
uploadacc = staff_member_required(uploadacc)

def uploadtransaction(request):
    succ =""
    if request.method == 'POST':
        #row =""
        succ =""
        form = XlsInputForm(request.POST, request.FILES)
        if form.is_valid():
            input_excel = request.FILES['input_excel']
            num = []
            rows = "testing"
            book = xlrd.open_workbook(file_contents=input_excel.read())
            sheet = book.sheet_by_index(0)
            for row_no in range(0, sheet.nrows):
                rows = sheet.row_values(row_no)
                num.append(rows)
                #num = raw_str.split(",")
            ncount = len(num)
            # print raw_str
            #try:
            from ruffwal.rsetup.models import tblaccount,tblsubgroup
            from ruffwal.posting.models import tbltransaction
            for k in num:
                j1 = k[0]#acccode
                j2 = k[1]#transdate
                j3 = k[2]#cheque no
                j4 = k[3]#particular
                j5 = k[4]#credit
                j6 = k[5]#debit
                j7 = k[6]# balance
                j8 = k[7]#transmode
                j9 = k[8]#recdate
                j10 = k[9]#user id
                j11 = k[10]#trans id
                j2_as_date = datetime.date(*xlrd.xldate_as_tuple(j2, 0)[:3])
                #j17_as_date = datetime.date(*xlrd.xldate_as_tuple(j4, 0)[:3])
                #print 'Last trans date',j2_as_date
                grc = tblaccount.objects.get(acccode = j1)
                savecon = tbltransaction(accname = grc.accname,acccode = j1,debit =j6,credit = j5,balance = j7,transid = str(j11),transdate =j2_as_date,particulars = j4,refno = j3,groupname = grc.groupname,subname = grc.subgroupname,userid = j10,recid = j11)
                savecon.save()
            succ = "Record Uploaded !!!"
            return render(request,'upload/upload.htm',{'form': form,'succ':succ})
            #except:
             #   succ ="Uploading Error "
            #return render(request,'upload/upload.htm',{'form': form,'succ':succ})
    else:
        form = XlsInputForm()
    return render(request,'upload/upload.htm', {'form': form,'succ':succ})
uploadtransaction = staff_member_required(uploadtransaction)
def uploadstudent(request):
    succ =""
    if request.method == 'POST':
        #row =""
        succ =""
        form = XlsInputForm(request.POST, request.FILES)
        if form.is_valid():
            input_excel = request.FILES['input_excel']
            num = []
            rows = "testing"
            book = xlrd.open_workbook(file_contents=input_excel.read())
            sheet = book.sheet_by_index(0)
            for row_no in range(0, sheet.nrows):
                rows = sheet.row_values(row_no)
                num.append(rows)
                #num = raw_str.split(",")
            ncount = len(num)
            #try:
            from ruffwal.rsetup.models import tblaccount
            for k in num:

                    surname = k[0]#transdate
                    firstname = k[1]#acccode
                    othername = k[2]#cheque no
                    address = k[3]#credit
                    sex = k[4]#debit
                    j2 = k[5]#particular
                    birth_place = k[6]# balance
                    state_of_origin = k[7]#transmode
                    lga = k[8]#recdate
                    studentpicture = k[9]#user id
                    fathername = k[10]#trans id
                    fatheraddress = k[11]#trans id
                    fathernumber = k[12]#trans id
                    fatheroccupation = k[13]#trans id
                    fatheremail = k[14]#trans id
                    prev_school = k[15]#trans id
                    prev_class = k[16]#trans id
                    admitted_class = k[17]#trans id
                    admitted_arm = k[18]#
                    admitted_session = k[19]#trans id
                    fullname = k[20]#trans id
                    admissionno = k[21]#trans id
                    house = k[22]#trans id
                    dayboarding = k[23]#trans id
                    varuser = k[24]#trans id
                    subclass = k[25]#trans id
                    newsession = '2013/2014'

                    birth_date = datetime.date(*xlrd.xldate_as_tuple(j2, 0)[:3])

                    submit = Student(birth_date= birth_date,admitted_session = admitted_session,firstname = firstname,surname = surname,othername = othername,address = address,sex = sex,birth_place = birth_place,state_of_origin =state_of_origin,lga = lga,fathername =fathername,fatheraddress = fatheraddress,fathernumber = fathernumber,fatheroccupation =fatheroccupation,fatheremail = fatheremail,prev_school =prev_school,prev_class = prev_class,admitted_class = admitted_class,admitted_arm = admitted_arm,admissionno = admissionno,house = house,dayboarding = dayboarding,subclass = subclass,userid = varuser,studentpicture = studentpicture)
                    submit.save()
                    #********************************************************
                    submit1 = Student(birth_date= birth_date,admitted_session = newsession,firstname = firstname,surname = surname,othername = othername,address = address,sex = sex,birth_place = birth_place,state_of_origin =state_of_origin,lga = lga,fathername =fathername,fatheraddress = fatheraddress,fathernumber = fathernumber,fatheroccupation =fatheroccupation,fatheremail = fatheremail,prev_school =prev_school,prev_class = prev_class,admitted_class = admitted_class,admitted_arm = admitted_arm,admissionno = admissionno,house = house,dayboarding = dayboarding,subclass = subclass,userid = varuser,studentpicture =  studentpicture)
                    submit1.save()
                    fullname = str(surname) + ' ' + str(firstname) + ' '+ str(othername)
                    #used = tblaccount(groupname = "CURRENT ASSETS",groupcode = "30000",subgroupname = "RECEIVABLES",subgroupcode="30200",datecreated = datetime.datetime.today(),userid =varuser,accname = fullname.upper(),acccode = admissionno,accbal= 0,accstatus ="ACTIVE",recreport ="STUDENTS" )
                    #used.save()

            succ = "Record Uploaded !!!"
            return render(request,'upload/upload.htm',{'form': form,'succ':succ})
            #except:
             #   succ ="Uploading Error "
            #return render(request,'upload/upload.htm',{'form': form,'succ':succ})
    else:
        form = XlsInputForm()
    return render(request,'upload/upload.htm', {'form': form,'succ':succ})
uploadstudent = staff_member_required(uploadstudent)

def uploadbill(request):
    succ =""
    if request.method == 'POST':
        #row =""
        succ =""
        form = XlsInputForm(request.POST, request.FILES)
        if form.is_valid():
            input_excel = request.FILES['input_excel']
            num = []
            rows = "testing"
            book = xlrd.open_workbook(file_contents=input_excel.read())
            sheet = book.sheet_by_index(0)
            for row_no in range(0, sheet.nrows):
                rows = sheet.row_values(row_no)
                num.append(rows)
                #num = raw_str.split(",")
            ncount = len(num)
            # print raw_str
            #try:
            from bill.models import tblbill

            for k in num:
                j1 = k[0]#class
                j2 = k[1]#desc
                j3 = k[2]#bill amount
                j4 = k[3]#acc code
                j5 = k[4]#day/boarding
                j6 = k[5]#term
                j7 = k[6]# userid
                savecon = tblbill(klass = str(j1),desc = str(j2),billamount =float(j3),acccode = str(j4),dayboarding = str(j5),term = str(j6),userid = str(j7))
                savecon.save()
            succ = "Record Uploaded !!!"
            return render(request,'upload/upload.htm',{'form': form,'succ':succ})
            #except:
            #   succ ="Uploading Error "
            #return render(request,'upload/upload.htm',{'form': form,'succ':succ})
    else:
        form = XlsInputForm()
    return render(request,'upload/upload.htm', {'form': form,'succ':succ})
uploadbill = staff_member_required(uploadbill)



def uploadbillname(request):
    succ =""
    if request.method == 'POST':
        #row =""
        succ =""
        form = XlsInputForm(request.POST, request.FILES)
        if form.is_valid():
            input_excel = request.FILES['input_excel']
            num = []
            rows = "testing"
            book = xlrd.open_workbook(file_contents=input_excel.read())
            sheet = book.sheet_by_index(0)
            for row_no in range(0, sheet.nrows):
                rows = sheet.row_values(row_no)
                num.append(rows)
                #num = raw_str.split(",")
            ncount = len(num)
            # print raw_str
            #try:
            from bill.models import tblexpenses

            for k in num:
                j1 = k[0]#class

                savecon = tblexpenses(name = str(j1))
                savecon.save()
            succ = "Record Uploaded !!!"
            return render(request,'upload/upload.htm',{'form': form,'succ':succ})
            #except:
            #   succ ="Uploading Error "
            #return render(request,'upload/upload.htm',{'form': form,'succ':succ})
    else:
        form = XlsInputForm()
    return render(request,'upload/upload.htm', {'form': form,'succ':succ})
uploadbillname = staff_member_required(uploadbillname)

def uploadadditionalbill(request):
    succ =""
    if request.method == 'POST':
        #row =""
        succ =""
        form = XlsInputForm(request.POST, request.FILES)
        if form.is_valid():
            input_excel = request.FILES['input_excel']
            num = []
            rows = "testing"
            book = xlrd.open_workbook(file_contents=input_excel.read())
            sheet = book.sheet_by_index(0)
            for row_no in range(0, sheet.nrows):
                rows = sheet.row_values(row_no)
                num.append(rows)
                #num = raw_str.split(",")
            ncount = len(num)
            # print raw_str
            #try:
            from bill.models import tbladditionalbill
            for k in num:
                j1 = k[0]#session
                j2 = k[1]#name
                j3 = k[2]#klass
                j4 = k[3]#term
                j5 = k[4]#bill amount
                j6 = k[5]#desc
                j7 = k[6]#acccode
                j8 = k[7]#user id
                if Student.objects.filter(fullname = j2):
                    admno = Student.objects.get(fullname = j2,admitted_session = '2012/2013').admissionno
                    arm = Student.objects.get(fullname = j2,admitted_session = '2012/2013').admitted_arm
                else:
                    admno = 'LC/0000000'
                    arm = 'A'
                savecon = tbladditionalbill(session = str(j1),admissionno = admno,name =str(j2),klass = str(j3),arm = arm,term = str(j4),billamount = float(j5),desc = str(j6),acccode = str(j7),userid = str(j8))
                savecon.save()
            succ = "Record Uploaded !!!"
            return render(request,'upload/upload.htm',{'form': form,'succ':succ})
            #except:
            #   succ ="Uploading Error "
            #return render(request,'upload/upload.htm',{'form': form,'succ':succ})
    else:
        form = XlsInputForm()
    return render(request,'upload/upload.htm', {'form': form,'succ':succ})
uploadadditionalbill = staff_member_required(uploadadditionalbill)

def uploadpostedbill(request):
    succ =""
    if request.method == 'POST':
        #row =""
        succ =""
        form = XlsInputForm(request.POST, request.FILES)
        if form.is_valid():
            input_excel = request.FILES['input_excel']
            num = []
            rows = "testing"
            book = xlrd.open_workbook(file_contents=input_excel.read())
            sheet = book.sheet_by_index(0)
            for row_no in range(0, sheet.nrows):
                rows = sheet.row_values(row_no)
                num.append(rows)
                #num = raw_str.split(",")
            ncount = len(num)
            # print raw_str
            #try:
            from bill.models import postedbill
            for k in num:
                j1 = k[0]#session
                j2 = k[1]#klass
                j3 = k[2]#term
                j4 = k[3]#userid
                savecon = postedbill(session = str(j1),klass = str(j2),term =str(j3),userid = str(j4))
                savecon.save()
            succ = "Record Uploaded !!!"
            return render(request,'upload/upload.htm',{'form': form,'succ':succ})
            #except:
            #   succ ="Uploading Error "
            #return render(request,'upload/upload.htm',{'form': form,'succ':succ})
    else:
        form = XlsInputForm()
    return render(request,'upload/upload.htm', {'form': form,'succ':succ})
uploadpostedbill = staff_member_required(uploadpostedbill)

