from django.urls import path

# from django.conf.urls import patterns, include, url
from setup.views import *


urlpatterns = [

    path('welcome/',welcomer),
    path('class/',classarm),

    # path('configuration/getlocation/',getlocation),
    path('configuration/getsection/',getsection),
    path('configuration/getsubsection/',getsubsection),
    path('configuration/getstream/',getstream),
    path('configuration/getdept/',getdept),
    path('configuration/getstreamajax/',getstreamajax),
    path('configuration/popupstreamajax/',popstreamajax),




    path('subject/',subject),
    path('configuration/getdepartment/',getdepartment),
    path('configuration/getdepartmentajax/',getdeptajax),
    path('getsubject/',getsubject),
    path('editsubject/<int:invid>/',editsubject),


    path('assessment/',setassessment),
    path('configuration/getpassessment/',viewgetassessmentajax),


    path('affective/',affective),
    path('configuration/getaffectionajax/',viewaffecajax),



    path('psychomotive/',psychomotoor),
    path('configuration/getpsychoajax/',viewpsychoajax),



    # path('assessment/',assessment),
    # path('configuration/getpassessment/',viewgetassessmentajax),



    path('grading/',gradings),
    path('configuration/getgradingajax/',getgradeajax),
    path('configuration/popupgrade/',popgrade),
    path('configuration/popsetgrade/',popsetgrade),
    path('configuration/popupgrade/edit/<int:vid>/',editgrade),


    # departments & roles
    path('departmentsandroles/',department),
    # houses
    path('interhouse/',house),
    path('arm/',addarm),
    path('classroom/',myclassroom),
    path('class/delete/<int:vid>/',deleteclasscode),
    path('arm/delete/<int:vid>/',deletearmcode),

    path('changeemail/',changeemail),

    path('subject_group/',subjectgroup),
    path('subjectgroup/delete/<int:vid>/',deletesubjectgroupcode),

    path('house/delete/<int:vid>/',deletehousecode),
    path('lga/',uploadlocalgovt),

]

