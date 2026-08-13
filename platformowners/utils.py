from sysadmin.models import *

from business.models import *
from student.models import *
import random
import datetime



import os
from django.conf import settings
import shutil





def ratifyuser(varuser):

    staff = tbluserprofile.objects.get(email=varuser,status=1)
    staffdet=staff.staffrec.id

    branch_code=staff.branch.branch_code


    mybranch=tblbranch.objects.get(branch_code=branch_code)
    admin = tblsectionmanager.objects.filter(branch=mybranch,status=1,staff=staffdet)
    staffdet = tblstaff.objects.get(email=varuser)
    
    if staff.platformadmin==0:

        sessions = tblcurrentsession.objects.filter(branch=mybranch)
        sids=[a.id for a in sessions]
        ss = sessions.count()
        if ss > 0:
            sessions= sessions.get(id =sids[-1]).session


        services= tblbusinessapp.objects.filter(branch=mybranch)

        admissions_officer = tbladmissionsofficer.objects.filter(branch=mybranch,staff= staffdet,
            status = True)


        ssteacher = tblsubjectteacher.objects.filter(branch=mybranch,staffrec= staffdet, session= sessions)
  


        
        classteacher=  tblclassteacher.objects.filter(branch= mybranch, staffrec=staffdet,
            status = 1,session = sessions)





        user_details={'varuser':varuser,
        'company':mybranch,
        'pincode':staff,
        'admin':admin,
        'admissions_officer':admissions_officer,
        'app':services,
        'sessions':sessions,
        'subteacher':ssteacher,
        'classteacher':classteacher,
        'staff':staffdet,
        'branch':mybranch}
    
    else:

        user_details={'varuser':varuser,
        'company':mybranch,
        'pincode':staff,
        'admin':admin,
        'staff':staffdet,
        'branch':mybranch}




    return user_details




def ratifystudent(varuser):

    student = tblstudents.objects.get(admissionno=varuser)

    branch_code=student.branch.branch_code

    mybranch=tblbranch.objects.get(branch_code=branch_code)

    sessions = tblcurrentsession.objects.filter(branch=mybranch)
    sids=[a.id for a in sessions]
    ss = sessions.count()
    if ss > 0:
        sessions= sessions.get(id =sids[-1]).session


    services= tblbusinessapp.objects.filter(branch=mybranch)

    user_details={'varuser':varuser,
    'company':mybranch,
    'app':services,
    'sessions':sessions,
    'branch':mybranch}
    

    return user_details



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


def generate_general_code():
    krt = random.randint(1,9)
    pyb = random.randint(0,9)
    qtv = random.randint(0,9)
    bb = random.randint(0,9)
    vb = random.randint(0,9)
    hz = random.randint(0,9)
    ywq = random.randint(0,9)
    xfg = random.randint(0,9)
    zvv = random.randint(0,9)
    a = random.randint(0,9)
    hzp = random.randint(0,9)
    yq = random.randint(0,9)
    xj = random.randint(0,9)
    zp = random.randint(0,9)
    au = random.randint(0,9)
    pin =  str(krt) + str(pyb) + str(qtv) + str(bb)+ str(vb) + str(hz) + str(ywq) + str(xfg) + str(zvv)+ str(a) + str(hzp) + str(yq) + str(xj) + str(zp)+ str(au)

    return pin



def reportsheet(branch):
    rr=['Mid term', 'End term']

    rep = tblreportsheet.objects.filter(branch = branch)

    for x in rr:
        rx = rep.filter(reportsheet=x)

        if rx.count() == 0:
            tblreportsheet(branch=branch,reportsheet=x,status=0).save()

    return 'ok'





def currentsession(branch):
    
    today = datetime.datetime.now()
    tm = today.month
    yr=today.year

    if tm == 9 or tm == 10 or tm == 11 or tm == 12:
        nxt_yr = yr + 1 
        session = f"{yr}/{nxt_yr}"

    if tm == 1 or tm == 2 or tm == 3 or tm == 4:
        prev_yr = yr - 1
        session = f"{prev_yr}/{yr}"

    if tm == 5 or tm == 6 or tm == 7 or tm == 8:
        prev_yr = yr - 1
        session = f"{prev_yr}/{yr}"


    ccc = tblcurrentsession.objects.filter(branch=branch , session = session)
    if ccc.count() == 0:
        tblcurrentsession(branch=branch , session = session).save()
        
    return session


def terms(branch,session):
    hh= tblplatformterms.objects.all()


    for t in hh:
        term=t.term
        tt= tblterm.objects.filter(branch=branch, session=session, term=term)
        if tt.count() == 0:
            tblterm(branch=branch,session=session,status=0,duration=100, term=term).save()

    return 'ok'




def find_folder(folder_name,new_folder_name,old_filename, new_filename):
    for root, dirs, files in os.walk(settings.BASE_DIR):
        if folder_name in dirs:

            base_dir = os.path.join(root,folder_name)

            new_path = os.path.join(root,new_folder_name)

            shutil.copytree(base_dir, new_path)

   
            old_file_path = os.path.join(new_path, old_filename) # 3. Build full paths for file rename
            new_file_path = os.path.join(new_path, new_filename)


            os.rename(old_file_path, new_file_path)# 4. Rename the file

    return new_path




def copy_folder_and_rename_file(src_folder, new_folder_name, old_filename, new_filename):
    # 1. Create the new folder path
    base_dir = os.path.dirname(src_folder)
    new_folder_path = os.path.join(base_dir, new_folder_name)

    # 2. Copy folder
    shutil.copytree(src_folder, new_folder_path, dirs_exist_ok=True)

    # 3. Build full paths for file rename
    old_file_path = os.path.join(new_folder_path, old_filename)
    new_file_path = os.path.join(new_folder_path, new_filename)

    # 4. Rename the file
    os.rename(old_file_path, new_file_path)

    return new_folder_path, new_file_path




