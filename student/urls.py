from django.urls import path

# from django.conf.urls import patterns, include, url
from student.views import *


urlpatterns = [
    path('wel/',welhome),
    path('',index),
    path('register/',handler),
    path('register/yesno/',yesno),
    path('register/yess/',yess),
    path('register/noh/',noh),
    path('register/admissions/',oyes),
    path('register/loadklass/',loadklass),
    path('register/loadarm/',loadarm),
    path('register/loadsubgroup/',loadsubgrp),
    path('register/new/',registern),
    path('admno/',getadmno),
    
    # path('register/student/register/',regnew),
    path('subclass/',getsubclass),
    path('findstudent/',autocomplete),

   # path('edit/',edit_registration),
   # path('withdraw/',withdraw_student),
   # path('return/',return_withdrawn_student),
   
    path('ajaxlga/',getlocal),
    

    path('editregistration/',editreg),
    
    path('editregistration/parent/',editparent),
    # path('editregistration/academics/',editacad),

    path('studentinfo/',getstuinfo),
    path('autopost/',getstuinfoauto),
    path('studentreport/',studentreport),
    #path('studentreportpdf/',studentreppdf),


    path('letter/',letter),

    path('changeklassroom/',changeklassroom),
    path('getstudent/',getstudent),

    path('kkkkkk/',changeklaspop),
    path('changeklassroom/<int:vid>/',changeroom),
    path('getstudent/',getstudent),


    path('changedept/',changeklassroom),
    path('getstudent/',getstudent),
    path('studentreport/',studentreport),




    path('withdraw_student/',withdrawstudent),
    path('withdrawajax/',withdrawajax),
    

    path('student_return/',returngonestudent),
    path('studentinfogone/',getstuinfogone),
    path('returnajax/',returnajax),



    
    path('withdrawn_report/',withdrawnreport),
    path('success/',studentsuccessful),
    path('search/<int:vid>/',searchstudent),
    path('profile/',searchprofile),
    path('search_ajax/',studentsearchajax),
    path('search_ajax1/',studentsearchajax1),
    path('unauthorised/',unauthorised),



   # path('report/student/', TemplateView.as_view(template_name='student/student_report.html')),
    #path('report/student/list/',get_report),
    #path('report/student/(?P<pk>\d+)/', DetailView.as_view(template_name='student/student_detail.html', model=models.Student)),
    #path('report/withdrawn/', TemplateView.as_view(template_name='student/withdrawn_report.html')),
    #path('report/withdrawn/list/',get_report', {'type': 'withdrawn'}),

    #path('find/',autocomplete),
    #path('find/gone/',autocomplete', {'gone': True}),
    #path('getlga/(?P<state>\w+)/',get_lga_as_list),

    #path('getform/',edit_registration', {'is_ajax': True}),
    #path('getform/return/',return_withdrawn_student', {'is_ajax': True}),
    #path('getform/withdraw/',withdraw_student', {'is_ajax': True}),

    #url(r'success/', TemplateView.as_view(template_name='student/success.html')),
]
