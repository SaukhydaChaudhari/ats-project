from django.urls import path
from . import views

urlpatterns = [


    path('login/',  views.login_view,  name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard, name='dashboard'),

    path('api/jobs/', views.get_jobs, name='get_jobs'),
    path('api/jobs/add/', views.add_job, name='add_job'),
    path('api/jobs/delete/<int:job_id>/', views.delete_job, name='delete_job'),

    path('api/candidates/', views.get_candidates, name='get_candidates'),
    path('api/candidates/add/', views.add_candidate, name='add_candidate'),
    path('api/candidates/delete/<int:candidate_id>/', views.delete_candidate, name='delete_candidate'),

    path('api/applications/', views.get_applications, name='get_applications'),
    path('api/applications/add/', views.add_application, name='add_application'),
    path('api/applications/status/<int:app_id>/', views.update_application_status, name='update_status'),
    path('api/applications/delete/<int:app_id>/', views.delete_application, name='delete_application'),

    path('api/analytics/', views.analytics, name='analytics'),
]



