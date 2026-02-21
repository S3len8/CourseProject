from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, Http404, HttpResponseForbidden, JsonResponse
from .models import Course, Category, Lesson, TrainingRating, Enrollment, WorkoutProgress, CourseProgress, LessonMaterial
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import LessonMaterialForm


def index(request):
    trainings = Course.objects.all()
    return render(request, template_name='shop/all_trainings.html', context={'trainings': trainings})


def single_course(request, training_id):
    user = request.user
    training = get_object_or_404(Course, pk=training_id)
    images = training.images.all()

    workouts = getattr(training, 'workouts', Course.objects.all())
    total = workouts.count()

    if user.is_authenticated:
        has_access = (
            user.is_superuser
            or user == training.trainer
            or training.members.filter(id=user.id).exists()
        )

        progress = CourseProgress.objects.filter(training=training, member=user).first()

        if progress:
            if progress.progress == 100 and has_access:
                progress_message = "🎉 Вітаємо! Ви повністю пройшли це тренування."
            else:
                progress_message = f"Ваш прогрес у цьому тренуванні: {progress.progress}%"
        else:
            progress_message = "Ваш прогрес ще не збережено."

        completed_workouts = WorkoutProgress.objects.filter(
            user=user, workout__training=training, completed=True
        )
        completed_ids = completed_workouts.values_list('workout_id', flat=True)

        completed_count = completed_workouts.count()
        progress_percent = int((completed_count / total) * 100) if total > 0 else 0

    else:
        has_access = False
        progress_message = "Увійдіть, щоб ваш прогрес зберігався."
        completed_ids = []
        progress_percent = 0  # ❗️Постійно 0%

    return render(request, 'shop/training.html', {
        'training': training,
        'progress_message': progress_message,
        'has_access': has_access,
        'workouts': workouts,
        'completed_workouts_ids': completed_ids,
        'progress_percent': progress_percent,
        'no_access': not has_access and user.is_authenticated is False,
        'images': images,
    })


@login_required
def lessons(request, training_id):
    training = get_object_or_404(Course, id=training_id)
    completed = WorkoutProgress.objects.filter(user=request.user, completed=True).values_list('workout_id', flat=True)
    user = request.user

    if (
            user.is_superuser
            or user == training.trainer
            or training.members.filter(id=user.id).exists()
    ):
        workouts_list = training.workout.all()
    else:
        return HttpResponseForbidden("Ви не записані на цей курс і не можете бачити його уроки.")

    return render(request, "shop/workout.html", {
        "training": training,
        "workouts": workouts_list,
        'completed_workouts': completed
    })


@login_required
def lesson_detail(request, training_id, workout_id):
    workout = get_object_or_404(Lesson, id=workout_id, training__id=training_id)
    training = get_object_or_404(Course, id=training_id)
    user = request.user

    material, created = LessonMaterial.objects.get_or_create(
        workout=workout,
        defaults={'created_by': user}
    )

    can_edit = user.is_staff or user == workout.training.trainer

    if request.method == "POST" and can_edit:
        form = LessonMaterialForm(request.POST, request.FILES, instance=material)
        if form.is_valid():
            form.save()

    else:
        form = LessonMaterialForm(instance=material)

    if user.is_authenticated:
        progress, created = WorkoutProgress.objects.get_or_create(user=user, workout=workout)
        if not progress.completed:
            progress.completed = True
            progress.save()

            total_workouts = training.workout.count()

            completed_lessons = WorkoutProgress.objects.filter(
                user=user,
                workout__training=training,
                completed=True
            ).count()
            percent = int((completed_lessons / total_workouts) * 100) if total_workouts > 0 else 0

            CourseProgress.objects.update_or_create(
                training=training, member=user,
                defaults={'progress': percent}
            )

    context = {
        'workout': workout,
        'training': training,
        'material': material,
        'form': form,
        'can_edit': can_edit,
    }

    return render(request, 'shop/workout_detail.html', context)


@require_POST
@login_required
def rate_course(request, training_id):
    training = get_object_or_404(Course, id=training_id)
    rating_value = int(request.POST.get('rating', 0))

    if 1 <= rating_value <= 5:
        TrainingRating.objects.update_or_create(
            training=training,
            member=request.user,
            defaults={'rating': rating_value},
        )

    return redirect('shop:training', training_id=training_id)


@login_required
def course_students(request, training_id):
    training = get_object_or_404(Course, id=training_id)

    if training.trainer != request.user:
        return HttpResponseForbidden("Ви не маєте доступу до студентів цього курсу.")

    members = training.members.all()

    return render(request, 'shop/workout_members.html', {
        'training': training,
        'members': members,
    })


def courses_list(request):
    user = request.user
    trainings = Course.objects.all()
    categories = Category.objects.all()

    title_query = request.GET.get('title', '').strip()
    category_query = request.GET.get('category', '').strip()
    price_query = request.GET.get('price', '').strip()

    if title_query:
        trainings = trainings.filter(title__icontains=title_query)
    if category_query:
        trainings = trainings.filter(category__id=category_query)
    if price_query == 'free':
        trainings = trainings.filter(price=0)
    elif price_query == 'paid':
        trainings = trainings.filter(price__gt=0)

    if user.is_authenticated:
        for training in trainings:
            total_workouts = training.workout_set.count()
            completed_workouts = WorkoutProgress.objects.filter(
                user=user, workout__training=training, completed=True
            ).count()

            if total_workouts > 0:
                progress_percent = round((completed_workouts / total_workouts) * 100)
            else:
                progress_percent = 0

            training.progress_percent = progress_percent
    else:
        for training in trainings:
            training.progress_percent = 0

    return render(request, 'shop/all_trainings.html', {
        'trainings': trainings,
        'categories': categories,
    })