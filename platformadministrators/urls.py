from django.urls import path

# from django.conf.urls import patterns, include, url
from platformadministrators.views import *


urlpatterns = [

	 path('onboarding/client/', homewelcome),

	 path('onboarding/client/school/', newschool),
	 path('onboarding/client/school/edit/', editschool),

	 

	 path('onboarding/client/branches/', newbranch),
	 path('onboarding/client/branches/select/', selectbranch),
	 path('onboarding/client/branches/new/', newbranch),



	 path('onboarding/client/section/getclient/', getclient),
	 path('onboarding/client/section/getlocation/', getlocation),


	 path('onboarding/client/sections/', newsection),
	 path('onboarding/client/section/select/view/', selectsection),

	 path('onboarding/client/sections/enter/', entersection),


	 path('onboarding/client/section/getsubsections/', getsubsection),

	path('onboarding/client/subsection/getsubsection/', getsubsection),

	 path('onboarding/client/subsections/', subsection),
	 path('onboarding/client/section/getsections/', getsection),
	 path('onboarding/client/view/subsection/', subsectview),
	 path('onboarding/client/select/subsection/', subsec),	



	 path('onboarding/client/apps/', setapp),
	 path('onboarding/client/apps/select/view/', selectapp),
	 path('onboarding/client/select/popapp/', sectionapp),


	 path('onboarding/client/termnames/', termnames),
	 path('onboarding/client/termnames/select/', settermname),
	 path('onboarding/client/term/termpop/', termpop),



	 path('onboarding/client/classrooms/', streamm),
	 path('onboarding/client/streamview/', streamviw),

	 path('onboarding/client/classrooms/popstream/', popstreamm),




	 path('onboarding/client/departments/', department),
	 path('onboarding/client/departmentview/', departmentview),
	 path('onboarding/client/dept/popdepartment/', popdepartment),

	 path('onboarding/client/domain/', domain),	 
	 path('onboarding/client/domain/domajax/', domainajax),
	 path('onboarding/client/view/domain/', viewdomain),
	 path('onboarding/client/popview/domain/', popviewdomain),

	 # path('onboarding/clien t/psycho/', psychomotive),
	 # path('onboarding/client/view/psycho/', viewpsycho),

	 # path('onboarding/client/popview/psycho/', popviewpsyche),


	 path('onboarding/client/grading/', grading),
	 path('onboarding/client/viewtray/', gradeajax),



	 path('onboarding/client/view/grading/', viewgrading),
	 path('onboarding/client/popview/grading/', popviewgrading),


	 path('onboarding/client/subjects/', subjects),
	 path('onboarding/client/subjects/select/view/', selectsubject),



	 path('onboarding/client/assessments/', assessment),
	 path('onboarding/client/assessmet/asesajax/', assessementajax),
	 path('onboarding/client/viewasses/ajax/', assesseview),



	 path('onboarding/client/reportsheet/', assessment),
	 path('onboarding/client/assessmet/asesajax/', assessementajax),
	 path('onboarding/client/viewasses/ajax/', assesseview),



	 path('onboarding/client/section/findlocation/', findlocation),
	 path('onboarding/client/grading/findsection/', findsection),
	 path('onboarding/client/grading/findsubsection/', findsubsection),




	 path('onboarding/client/mapping/', mapping),
	 path('onboarding/client/mapping/maajax/', mapping_ajax),



	 path('onboarding/client/schooladmin/', newadmin),
	 path('onboarding/client/schooladmin/select/view/', setadmin),
 



	 ]