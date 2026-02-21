from django.contrib import admin
from .models import Course, Category, Lesson, TrainingRating, WorkoutProgress, LessonMaterial, TrainingImage
from django.core.exceptions import ValidationError

# Register your models here.
admin.site.site_header = "Training Admin"
admin.site.site_title = "My Training"
admin.site.index_title = "Welcome to the courses admin area"


class CoursesInLine(admin.TabularInline):
    model = Course
    extra = 1
    exclude = ['created_at']


class CategoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    fieldsets = [
        (None, {'fields': ['title']}),
        ('Dates', {
            'fields': ['created_at'],
            'classes': ['collapse']})
    ]
    inlines = [CoursesInLine]


class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'description', 'data')
    filter_horizontal = ('training',)


@admin.register(TrainingRating)
class CourseRatingAdmin(admin.ModelAdmin):
    list_display = ('training', 'member', 'rating', 'created_at')
    list_filter = ('rating', 'training')


class WorkoutProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'completed')


@admin.register(LessonMaterial)
class LessonMaterialAdmin(admin.ModelAdmin):
    list_display = ('created_by', 'updated_at')
    # filter_horizontal = ('workout', )


class CourseImageInline(admin.TabularInline):
    model = TrainingImage
    extra = 1


class TrainingAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'category', 'trainer')
    filter_horizontal = ('members',)
    inlines = [CourseImageInline]

    class Meta:
        verbose_name = "Матеріал уроку"


admin.site.register(Category, CategoryAdmin)
admin.site.register(Course, TrainingAdmin)
admin.site.register(Lesson, LessonAdmin)
admin.site.register(WorkoutProgress, WorkoutProgressAdmin)