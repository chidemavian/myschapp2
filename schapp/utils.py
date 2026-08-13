import os
from django.conf import settings
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives





from django.db.models import Max,Sum

from platformowners.models import *
from platformadministrators.models import *
import random
from business.models import *
from staff.models import *
from sysadmin.models import *
from django.conf import settings


def passwordlink(receiver_email,password,company):

    subject = 'Your password just arrived'
    from_email = settings.EMAIL_HOST_USER
    to = receiver_email
    # to = 'njo4mi@gmail.com'

    text_content = render_to_string('passlink.txt', { 'company': company,'password':password ,'email':receiver_email,'link':settings.LINK})
    html_content = render_to_string('passlink.html', { 'company': company,'password':password,'email':receiver_email,'link':settings.LINK})

    msg = EmailMultiAlternatives(subject, text_content, from_email, [to])
    msg.attach_alternative(html_content, "text/html")
    msg.send()




def generate_code():
    krt = random.randint(1,9)
    pyb = random.randint(0,9)
    qtv = random.randint(0,9)
    bb = random.randint(0,9)
    vb = random.randint(0,9)
    hz = random.randint(0,9)
    ywq = random.randint(0,9)
    xfg = random.randint(0,9)

    pin =  str(krt) + str(pyb) + str(qtv) + str(bb)+ str(vb) + str(hz) + str(ywq) + str(xfg)
    return pin


def newstart():


    pla = tblplatformowners.objects.filter(email = 'louisann@gmail.com',status= 1)

    if pla.count() == 0:
        tblplatformowners(email = 'louisann@gmail.com',
            platformowners_code = 455644565,
            surname = 'chibugwu',
            firstname= 'nneoma',
            othername= 'louisa',
            status= 1).save()


    pla=pla.get()



    pla2 = tblplatformadministrators.objects.filter(platformowner = pla,
        email = 'louisann@gmail.com',status= 1)

    if pla2.count() == 0:
        tblplatformadministrators(platformowner = pla,
        email = 'louisann@gmail.com',
        platformadministrators_code = 7890809,
        status= 1).save()

    pla2 = pla2.get()




    g= ['Educational','Religious']
    ttp =tblplatformclient.objects.all()
    code=generate_code()

    for v in g:
        vb = ttp.filter(client_type = v)
        if vb.count()== 0:
            tblplatformclient(client_type=v,status=1,client_type_code=code).save()

    pla3 = ttp.get(client_type=g[0])

    sch = tblschool.objects.filter(name = 'Nneoma Louisa')

    if sch.count() == 0:
        sch = tblschool(platformadmin = pla2,
            business_type = pla3,
            name = 'Nneoma Louisa',
            web = 'www.sheetly.com',
            ig='ig.com',
            twitter = 'twitter.com',
            fb= 'fb.com',
            youtube='yt.com',
            school_code=1001,
            status= 1,
            logo_coloured = '',
            logo_black = '').save()

    sch =sch.get()


    addr = tblbranch.objects.filter(company=sch,status = 1)

    if addr.count() == 0:
        addr = tblbranch(address = 'Heaven Avenue, Sky gate',company=sch,
            branch_code= generate_code(),
            phone= 909786465,
            status = 1).save()


    addr=addr.get()





    sta = tblstaff.objects.filter(branch=addr, email='louisann@gmail.com',status= 1)


    if sta.count() ==0:
        tblstaff(branch=addr,surname='Chibugwu',
            firstname='Nneoma',
            othername='Louisa',
            email='louisann@gmail.com',
            phone=8020998283,
            photo='',
            staff_code=999,
            status= 1).save()


    sta =sta.get()


    vuser = tbluserprofile.objects.filter(email = 'louisann@gmail.com')


    if vuser.count() == 0:
        vuser = tbluserprofile(branch= addr,
            platformownwer = 1,
            platformadmin = 1,
            email = 'louisann@gmail.com',
            password = 'owner',
            staffrec=sta,status = 1).save()




    sec = tblplatformsections.objects.all()


    sss=['Nursery','Primary','Secondary']

    for k in sss:
        dc = sec.filter(section=k)
        sp= ttp.get(client_type='Educational')
        if dc.count() == 0:
            tblplatformsections(platformowner=pla,section_type= sp,section= k,
                section_code = generate_code(),status= 1).save()
        if dc.count() == 1:
            tblplatformsubsections


    sss2=['Catechism']

    for k in sss2:
        dc = sec.filter(section=k)
        sp= ttp.get(client_type='Religious')
        if dc.count() == 0:
            tblplatformsections(platformowner=pla,section_type= sp,section= k,
                section_code = generate_code(),status= 1).save()



    apps_list= ['Student Bill','Reportsheet','CBT 1 (Internal Use)','CBT 2 (Admission Seekers)','Newsletters']

    apps= tblplatformapps.objects.all()

    for ap in apps_list:
        d = apps.filter(app = ap)
        if d.count() ==0 :
            tblplatformapps(app= ap,
                app_code = generate_code(),
                platformowner= pla,
                status= 1).save()



    term_list = ['First','Second','Third']
    term = tblplatformterms.objects.all()

    for t in term_list:
        t1 = term.filter(term = t)
        if t1.count() == 0:
            tblplatformterms(term= t,term_code =generate_code(),platformowner= pla,status=1).save()




    stream_list = ['JS 1','JS 2','JS 3']

    stream= tblplatformstreams.objects.all()

    sectionn =tblplatformsections.objects.get(section='Secondary')

    subsect = tblplatformsubsections.objects.get(subsection='Junior Secondary')



    for strr in stream_list :
        dd = stream.filter(stream=strr)
        if dd.count() == 0:
            tblplatformstreams(platformowner= pla,
                section= sectionn,
                subsection= subsect,
                stream = strr,
                stream_code = generate_code(),
                status= 1).save()


    stream_list = ['SS 1','SS 2','SS 3']

    subsect = tblplatformsubsections.objects.get(subsection='Senior Secondary')


    for strr in stream_list :
        dd = stream.filter(stream=strr)
        if dd.count() == 0:
            tblplatformstreams(platformowner= pla,
                section= sectionn,
                subsection= subsect,
                stream = strr,
                stream_code = generate_code(),
                status= 1).save()






    stream_list = ['Primary 1','Primary 2','Primary 3','Primary 4','Primary 5','Primary 6']

    sectionn =tblplatformsections.objects.get(section='Primary')

    subsect = tblplatformsubsections.objects.get(subsection='Primary')


    for strr in stream_list :
        dd = stream.filter(stream=strr)
        if dd.count() == 0:
            tblplatformstreams(platformowner= pla,
                section= sectionn,
                subsection= subsect,
                stream = strr,
                stream_code = generate_code(),
                status= 1).save()


    stream_list = ['Class 1','Class 2','Class 3','Class 4','Class 5']

    stream= tblplatformstreams.objects.all()

    sectionn =tblplatformsections.objects.get(section='Catechism')

    subsect = tblplatformsubsections.objects.get(subsection='Catechism')



    for strr in stream_list :
        dd = stream.filter(stream=strr)
        if dd.count() == 0:
            tblplatformstreams(platformowner= pla,
                section= sectionn,
                subsection= subsect,
                stream = strr,
                stream_code = generate_code(),
                status= 1).save()





    dept_list = ['Nursery']

    dept= tblplatformsubjectdept.objects.all()

    sectionn =tblplatformsections.objects.get(section='Nursery')

    subsect = tblplatformsubsections.objects.get(subsection='Nursery')



    for strr in dept_list :
        dd = dept.filter(dept=strr)
        if dd.count() == 0:
            tblplatformsubjectdept(platformowner= pla,
                section= sectionn,
                subsection= subsect,
                dept = strr,
                dept_code = generate_code(),
                status= 1).save()




    dept_list = ['Pry']

    sectionn =tblplatformsections.objects.get(section='Primary')

    subsect = tblplatformsubsections.objects.get(subsection='Primary')



    for strr in dept_list :
        dd = dept.filter(dept=strr)
        if dd.count() == 0:
            tblplatformsubjectdept(platformowner= pla,
                section= sectionn,
                subsection= subsect,
                dept = strr,
                dept_code = generate_code(),
                status= 1).save()


    dept_list = ['JS']

    sectionn =tblplatformsections.objects.get(section='Secondary')

    subsect = tblplatformsubsections.objects.get(subsection='Junior Secondary')



    for strr in dept_list :
        dd = dept.filter(dept=strr)
        if dd.count() == 0:
            tblplatformsubjectdept(platformowner= pla,
                section= sectionn,
                subsection= subsect,
                dept = strr,
                dept_code = generate_code(),
                status= 1).save()



    dept_list = ['Science','Commercial','Art','Remidial']

    sectionn =tblplatformsections.objects.get(section='Secondary')

    subsect = tblplatformsubsections.objects.get(subsection='Senior Secondary')



    for strr in dept_list :
        dd = dept.filter(dept=strr)
        if dd.count() == 0:
            tblplatformsubjectdept(platformowner= pla,
                section= sectionn,
                subsection= subsect,
                dept = strr,
                dept_code = generate_code(),
                status= 1).save()




    dept_list = ['Catechism']

    sectionn =tblplatformsections.objects.get(section='Catechism')

    subsect = tblplatformsubsections.objects.get(subsection='Catechism')



    for strr in dept_list :
        dd = dept.filter(dept=strr)
        if dd.count() == 0:
            tblplatformsubjectdept(platformowner= pla,
                section= sectionn,
                subsection= subsect,
                dept = strr,
                dept_code = generate_code(),
                status= 1).save()





    dom_list = ['Affective','Psychomotive']

    domain=tblplatformdomain.objects.all()

    for strr in dom_list :
        dd = domain.filter(domain=strr)
        if dd.count() == 0:
            tblplatformdomain(platformowner= pla,
                section_type= pla3,#line 80
                domain =strr,
                domain_code = generate_code(),
                status=1).save()




    aff_list = ['Punctuality','Honesty','Neatness','Self control','Reliability',
    'Perseverance','Politeness','Attentiveness','Cooperation','Initiatiave',
    'Self descipline','Politeness','Attentiveness','Reliability',
    'Social behaviour','Motivation','Contribution','Neatness','Punctuality']


    domain=tblplatformaffectivedomain.objects.all()

    # sectionn =tblplatformsections.objects.get(section='Secondary')
    # sectionn =tblplatformsections.objects.get(section='Primary')
    sectionn =tblplatformsections.objects.get(section='Primary')


    for strr in aff_list :
        dd = domain.filter(affective=strr,section=sectionn)
        if dd.count() == 0:
            tblplatformaffectivedomain(section_type= pla3,
                affective = strr,
                platformowner= pla,
                section= sectionn,
                affective_code = generate_code(),
                status= 1).save()







    psy_list = ['Hand writing','Sewing','Drawing','Dancing','Throwing',
    'Running','Skipping','Race','Jumping','Colouring']

    domain=tblplatformpsychomotivedomain.objects.all()

    for strr in psy_list :
        dd = domain.filter(psychomotive=strr,section=sectionn)
        if dd.count() == 0:
            tblplatformpsychomotivedomain(section_type= pla3,
                psychomotive = strr,
                platformowner=pla,
                section= sectionn,
                psychomotive_code = generate_code(),
                status= 1).save()




