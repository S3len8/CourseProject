from django.urls import path, include
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'shop'
urlpatterns = [
    path('', views.index, name='index'),
    path('<int:training_id>', views.single_course, name='training'),
    # path('login/', views.user_login, name='login'),
    # path('login/', views.user_logout, name='logout'),
    path('<int:training_id>/workouts/', views.lessons, name='lessons'),
    path('<int:training_id>/workouts/<int:workout_id>/', views.lesson_detail, name='workout_detail'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('training/<int:training_id>/rate/', views.rate_course, name='rate_course'),
    path('trainings/<int:training_id>/members/', views.course_students, name='course_students'),
    path('trainings/', views.courses_list, name='courses_list'),
    # path('lessons/<int:lesson_id>/toggle/', views.toggle_lesson_completion, name='toggle_lesson_completion'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)