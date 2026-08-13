from django.urls import path


from reportsheet.views import *


urlpatterns = [
    path('wel/', wel),

    path('studentreport/', studentreportll),
    path('homeroomklass/', homeroomklass),
    path('homeroomrpeport/', homeroomrpeport),
    path('getarmaff/', getarmaff),

    path('addsubject/', addsubject),







    path('enterca/', enterca),#Continueous Assessment for Secondary School
    path('getterm/', getterm),
    path('getclass/', getclass),
    path('getarmgrp/', getarmgroup),
    path('getsubject/', getsubject),
    path('getrep/', getrep),
    path('getstudent/', getallstudent),
    path('getsubjectscore1/', getsubjectscore1),
    path('editcas2both/<int:vid>/', editcas2bothtypespp),
    path('dataentryredirect/<int:vid>/', primary_url),





    path('ca_comments/', commentca),


    path('stucacom/', stucom),
    path('getstucommentca/', getcommentca),
    path('editcommentca1/<int:vid>/', editcommentca1),
    path('editcomment/<int:vid>/', editcomment),

    path('getstuprogress/', getprogress),
    path('getstudentacademic/', getstudentacademic1),



    path('getstusubject/', getstusubject),



    path('getsubject4student/', getsubject4student),

    path('half_term/', halfterm),
    path('psd/', psd),


    path('student/my_subjects/', mysubjects),

    path('student/my_subject_page/', mysubjectpage),
    path('student/my_results/', my_results),
    path('student/my_results_page/', my_results_page),
    path('student/my_broadsheet/', my_broad_page),

    # path('student/my_results_page/halfterm/', halfterm_student),

    path('student/myassess/', myassess),
    path('sn/class_notes/', stunotes),
    path('sn/pq/', pq),
    path('student/mybills/', mybills),
    # path('lib/choose/', options),
    path('student/printmybills/', printmybill),
    path('student/mystudykit/', mystudykit),
    path('student/mycomm/', mycomm),
    path('student/ca_student/', castudent),

    path('pupil/scripts/', my_scripts),

    # path('student/allscripts/', allscripts),

    path('class_list/', classlist),


    path('getmycourse/', hgkvkuu),
    path('stucourseform/', stucourseform),

    path('getarm/', getarm),


    path('getsubjectless/', getsubjectlesson),
    path('getassign/', getassign),
    path('editca/<int:vid>/', editca),


    path('editcas/<int:vid>/', editcas),  #End term magana***************

    path('editcas2/<int:vid>/', editcas2),   #mid term magana***************




  # path('editcas2both/<int:vid>/', editcas2bothtypes),   #both CAs magana old sch*********


    path('teacherrport/', teacher_report),
    path('editcap/<int:vid>/', editcapry),
    path('getsubjectscore/', getsubjectscore),

    path('getsubjectscore2/', getsubjectscore2),
    path('getsubjectscorep/', getsubjectscorep),



    path('courseform/<int:vid>/', studentcourseform),
    path('getstudentaff/', getstudentaff),
    path('classlist/', getstudentlist),
    path('getcomment/', getcomment),
    path('comment/', getcomm),
    path('getmycomment/', comment),
    path('getstucomment/', getcomment),

    path('getaffective/', getaffective),
    path('getpsyco/', getpsyco),
    path('editpsyco/<int:vid>/', editpsyco),
    path('getsubgroup/', changesubgrp),
    path('editgrp/<int:vid>/', editsubgrp),




    path('editcommentca2/<int:vid>/', editcommentca2),

    path('editaffective/<int:vid>/', editaffective),

    path('getstudentsubject/', getstudentsubject),

    path('getmoresubject/', getmoresubject),
    path('getmorestudentsubject/', getmorestudentsubject),
    path('addmoresubject/', addmoresubject),
    path('deletemoresubject/', deletemoresubject),
    path('confirmdeletemoresubject/<int:vid>/', confirmdeletemoresubject),
    path('principalcomment/', principalcomment),
    path('getstudentprinicipalcomment/', getstudentprincipalcomment),
    path('getprinicipalcomment/', getprincipalcomment),
    path('editcommentprin/<int:vid>/', editcommentprin),


    path('entercapry/', addsubject4pry),#Continueous Assessment for Primary School




    path('getsubject4studentpry/', getsubject4studentpry),
    path('getclassaffpry/', getclassaffpry),
    path('reportsheet/', reportsheets),
    path('reportopt/', reportopt),
    path('indreport/', indreport),
    path('mid-term-report/', reportsheetmidterm),
    path('broadsheet/', broadsheet),
    path('mid-term-broadsheet/', mid_term_broadsheet),
    path('access-denied/', unautho),

####******************************PERFORMANCES*********************
    path('performance/selection/', selsubject),
     path('getperformsubject/', pefsubject),
      path('getstudentperf/', getstudentperf),

    path('performance/overall/', seloverall),
     path('getstudentoverallperf/', getstudentoverallperf),


    path('secondary_print_assessment/<int:vid>/', secondary_teacher_report),

]


