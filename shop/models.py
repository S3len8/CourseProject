from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.db.models import Avg


# Create your models here.
class Category(models.Model):
    title = models.CharField(max_length=150)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


class Course(models.Model):
    title = models.CharField(max_length=150)
    price = models.FloatField()
    members_qty = models.IntegerField()
    reviews_qty = models.IntegerField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    created_at = models.DateTimeField(default=timezone.now)
    trainer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trained_training', null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    members = models.ManyToManyField(User, related_name='enrolled_training', blank=True)

    def average_rating(self):
        avg = self.ratings.aggregate(Avg('rating'))['rating__avg']
        return round(avg or 0, 1)

    @property
    def members_count(self):
        """Повертає кількість студентів, записаних на курс"""
        return self.members.count()

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Training"


class Lesson(models.Model):
    title = models.CharField(max_length=150)
    description = models.CharField(max_length=300)
    data = models.DateTimeField(default=timezone.now)
    training = models.ManyToManyField(Course, related_name="workout")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Workout"


class TrainingRating(models.Model):
    training = models.ForeignKey('Course', on_delete=models.CASCADE, related_name='ratings')
    member = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(default=5, choices=[(i, str(i)) for i in range(1, 6)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('training', 'member')  # один студент — одна оцінка

    def __str__(self):
        return f"{self.training.title} — {self.member.username}: {self.rating}"


class Enrollment(models.Model):
    member = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    training = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.member.username} → {self.training.title}"


class WorkoutProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    workout = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'workout')


class CourseProgress(models.Model):
    member = models.ForeignKey(User, on_delete=models.CASCADE)
    training = models.ForeignKey(Course, on_delete=models.CASCADE)
    progress = models.FloatField(default=0.0)
    completed = models.BooleanField(default=False)


class LessonMaterial(models.Model):
    workout = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='workout_material')
    top_text = models.TextField(blank=True, null=True)
    image1 = models.ImageField(upload_to='workout_images/', blank=True, null=True)
    image2 = models.ImageField(upload_to='workout_images/', blank=True, null=True)
    bottom_text = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "WorkoutMaterial"


class TrainingImage(models.Model):
    training = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='training_images/')

    def __str__(self):
        return f"Image for {self.training.title}"