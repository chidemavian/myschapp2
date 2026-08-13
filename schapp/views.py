from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import  Http404, HttpResponseRedirect, HttpResponse
from django.core.serializers.json import json


from schapp.utils import *
from platformowners.utils import *
# from sysadmin.models import *
# from sysadmin.forms import *
# from academics.models import *

from student.models import *
# # from student.forms import *
# from django.core.serializers.json import json
# from django.contrib.sessions.models import Session


# import datetime
# from datetime import date,time,datetime


# from utilities.views import *
# from bill.models import *
# # from bill.utils import getrandom
# # from setup.models import *
# from bisect import bisect_left
# import os
# from assessment.getordinal import *
# from django.core.mail import send_mail
# from schapp.settings import MEDIA_ROOT as m_root



# import shutil
# from shutil import copy2
# import schapp.settings
# import random


def index6(request):

    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user=tbluserprofile.objects.filter(email=email,password=password,status=1)

        if user.count() ==1:
            user=user.get()
            request.session['userid'] = user.email
            varuser = request.session['userid']
            return  HttpResponseRedirect('/welcome/')


        else:

            user=tblstudents.objects.filter(admissionno=email,surname=password)
            if user.count() == 1:
                user=user.get()
                request.session['userid'] = user.admissionno
                return HttpResponseRedirect('/welcome/')

        varerr = "Invalid Login Credentials, Contact Administrator"
        return render(request,'login.html',{'varerr':varerr})



    else:
        # newstart()
        return render(request,'login.html')




def passreset(request):
    if request.method=='POST':
        email=request.POST['email']

        try:
            ppp = tbluserprofile.objects.get(email=email)

        except:
            msg= 'Invalid Email'
            return render(request,'forgot.html',{'varerr':msg})


        password= ppp.password
        company = f"{ppp.staffrec.surname} {ppp.staffrec.firstname} {ppp.staffrec.othername}"


        passwordlink(email,password,company)

        msg="Check your email for details"


            ##send email


        return render(request,'forgot.html',{'varerr':msg})


    else:
        return render(request,'forgot.html')



def welcomecode(request):

    if  "userid" in request.session:
        varuser = request.session['userid']
        student = tblstudents.objects.filter(admissionno=varuser)

        if student.count() == 1:
            user = ratifystudent(varuser)

            return render(request,'dashboards.html',{'menu':user,
                'varuser':user['varuser'],
                'company':user['company'],
                'app':user['app'],})

        else:

            user = ratifyuser(varuser)

            dashboard=[]

            f={'user':user}
            dashboard.append(f)


            return render(request,'dashboard.html',
                {'dashboard':dashboard})

    else:
        return HttpResponseRedirect('/login/')




def logoutuser(request):
    try:
        del request.session['userid']
    except KeyError:
        pass
    return HttpResponseRedirect('/login/')