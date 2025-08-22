from django.urls import path

from . import views

urlpatterns = [path("index.html", views.index, name="index"),
	       path('UserLogin.html', views.UserLogin, name="UserLogin"), 
	       path('UserLoginAction', views.UserLoginAction, name="UserLoginAction"),
	       path('Register.html', views.Register, name="Register"),
	       path('RegisterAction', views.RegisterAction, name="RegisterAction"),
	       path('AdminLogin.html', views.AdminLogin, name="AdminLogin"), 
	       path('AdminLoginAction', views.AdminLoginAction, name="AdminLoginAction"),
	       path('AddVolunteer', views.AddVolunteer, name="AddVolunteer"), 
	       path('AddVolunteerAction', views.AddVolunteerAction, name="AddVolunteerAction"),
	       path('AddShelter', views.AddShelter, name="AddShelter"),
	       path('AddShelterAction', views.AddShelterAction, name="AddShelterAction"),
	       path('ViewShelter', views.ViewShelter, name="ViewShelter"),
	       path('ViewDonation', views.ViewDonation, name="ViewDonation"),

	       path('DonateAmount.html', views.DonateAmount, name="DonateAmount"),
	       path('DonateAmountAction', views.DonateAmountAction, name="DonateAmountAction"),
	       path('ViewDonorShelter', views.ViewDonorShelter, name="ViewDonorShelter"),

	       path('RaiseAlert.html', views.RaiseAlert, name="RaiseAlert"),
	       path('RaiseAlertAction', views.RaiseAlertAction, name="RaiseAlertAction"),

	       path('ViewAlert', views.ViewAlert, name="ViewAlert"),
	       path('UpdateStatus', views.UpdateStatus, name="UpdateStatus"),
	       path('Download', views.Download, name="Download"),
	       path('UserMap', views.UserMap, name="UserMap"),
]