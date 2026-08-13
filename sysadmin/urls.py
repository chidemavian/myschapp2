from django.urls import path


from sysadmin.views import *



urlpatterns = [
    path('createuser/', creatuser),
    path('user_ajax/', usersearchajax),
    path('users_ajax/', usersearchajax1),
    path('backup-db/', backup),
    path('setdeadlines/', setdl),
    path('cf/deadlines/', cfsetdl),
    path('rst/dl/', rsetr),
    path('subclass/', getsubclass), 
    path('comauto/', comauto),
    path('comauto/range/', ajaxrange),
    path('comauto/popato/', popcomajax),

    path('getusermain/', getuseraccountmain),
    path('edituser/<int:vid>/', editusermain),
    path('getacademic/', getstudentacademic),
    path('edituseraca/<int:vid>/', edituseraca),
    path('edithomescreen/<int:vid>/', editmyhome),
    path('getadmin/', getadmin),
    path('homeview/', homeview),
    path('edituseradmin/<int:vid>/', edituseradmin),
    path('unauto/', adminunautomain),
    path('resetuser/', resetusermain),
    path('duration/', durations),
    path('date/', daterr),
    path('classteacher/', classteachermain),



    path('admissionsofficer/', admissionsofficer),
    path('getadoff/', admisionso),
    path('admissionsofficer/<int:vid>/', deleteaddoff),


    path('subject_group/', subjectgroupmain),


    path('getteacher/', getclassteacher), 
    path('getcommm/', getautocom), 
    path('editautocomment/<int:vid>/', editautocomment),
    path('deleteclassteacher/<int:vid>/', deleteclassteacher),
    path('deleteduration/<int:vid>/', deleteduration),


    path('deletedate/<int:vid>/', deletedate),


    path('userviews/', userviews),


    path('getuser/', autocomplete),

    path('getname/', autocompletes),

    path('subjectteacher/', subjectteachermain),
    path('getsubjectteacher/', getsubjectteacher),

    path('getgrpteacher/', getgrpteacher),


    path('deletesubjectteacher/<int:vid>/', deletesubjectteacher),
    path('deletegrpteacher/<int:vid>/', deletegrpteacher),


    path('principal/', principalmain),

    path('population/', population),

    path('getprincipal/', getprin),
    path('deleteprincipal/<int:vid>/', deleteprincipal),
    path('page-expire/<int:vid>/',expire),
    path('paybill/',paybill),
    path('term-status/',termenable),

    path('reportsheet/dataentry/',dataentry),
    path('reportsheet/excemptions/', excemptions),

    path('reportsheet/',reportable),
    path('student-promotion/',student_promotion),
    path('update-calendar/',calendar_update),
    path('online-result/',online_result),
    path('online-statement/',online_statement),
    path('subject-report/', subject_report),
    path('subject-reportajax/', subrepajax),
    path('coco/', codi),
    path('autorun/', autorun),
    path('getcodi/', getcodi),
    path('deletecoco/<int:vid>/', deletecoco),



]
