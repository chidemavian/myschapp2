from django import forms



class parentForm(forms.Form):
    surname=forms.CharField(max_length=19)
    firstname = forms.CharField(label='First Name', max_length=75)
    othername = forms.CharField(label= 'Other Names', max_length=75,required=False)
    address = forms.CharField(label= 'Address', max_length=200,widget=forms.Textarea(attrs={'cols':'30','rows':'1'}))
   
    fatherphone = forms.CharField(label='Whatssapp Number', max_length=75,required=False)
    fatheremail = forms.EmailField(label= 'Email', max_length=75)

    motherphone = forms.CharField(label= 'Whatssapp Number', max_length=75)
    e_mail = forms.EmailField(label= 'Email', max_length=75)

    parentpicture = forms.ImageField(required=False,widget=forms.FileInput(attrs={'size':'5'}),label='Parent Picture')
    





class StudentRegisterForm(forms.Form):
    # admitted_session = forms.CharField(max_length=12, label='Session', widget=forms.TextInput(attrs={'readonly': 'readonly'}))#,initial=sess)
    firstname = forms.CharField(label='First Name', max_length=75)
    surname = forms.CharField(label= 'Surname', max_length=75)
    othername = forms.CharField(label= 'Other Names', max_length=75,required=False)
    address = forms.CharField(label= 'Address', max_length=200,widget=forms.Textarea(attrs={'cols':'30','rows':'1'}))
    studentpicture = forms.ImageField(required=False)
    # studentpicture = forms.ImageField(required=False,widget=forms.FileInput(attrs={'size':'5'}),label='Student Picture')
    birth_date = forms.DateField(label= 'Date Of Birth')
    admitted_class=forms.CharField(label="admitted_class")
    admitted_arm=forms.CharField(label="admitted_arm")
    house=forms.CharField(label="house")
    admitted_session= forms.CharField(label="admitted_session")
    admissionno=forms.CharField(label="admission No")

    def __init__(self, *args):
        super(StudentRegisterForm, self).__init__(*args)
