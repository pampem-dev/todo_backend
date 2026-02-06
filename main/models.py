from django.db import models

import uuid

from django.core.exceptions import ValidationError



class User(models.Model):
    user_id = models.UUIDField(primary_key=True, editable=False)
    email = models.EmailField(unique=True, blank=False)
    password = models.CharField(max_length=128, blank=False)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    last_login = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        # Custom validation to prevent numbers in names 
        def validate_name_field(value, field_name):
            if any(char.isdigit() for char in value):
                raise ValidationError({field_name.lower(): f'{field_name} cannot contain numbers.'})

        if self.first_name:
            validate_name_field(self.first_name, 'First name')
        if self.last_name:

            validate_name_field(self.last_name, 'Last name')

    def __str__(self):
        return self.email

    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    def is_authenticated(self):
        """Required by Django REST framework permissions"""
        return True

    def is_anonymous(self):
        """Required by Django REST framework permissions"""
        return False



    def save(self, *args, **kwargs):
        if not self.user_id:
            # Generate formatted UUID directly - no conversion needed
            # self.user_id = generateFormattedUUID()
            # Use standard UUID for now
            self.user_id = str(uuid.uuid4())
        super().save(*args, **kwargs)



    class Meta:
        db_table = 'user'
        ordering = ['-created_at']
        managed = True
        verbose_name = "User"
        verbose_name_plural = "Users"

class History(models.Model):
    history_id = models.UUIDField(primary_key=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='history')
    action = models.CharField(max_length=50, choices=[
        ('added', 'Added'),
        ('updated', 'Updated'),
        ('completed', 'Completed'),
        ('deleted', 'Deleted'),
        ('uncompleted', 'Uncompleted'),
    ])
    title = models.CharField(max_length=200)
    time = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.history_id:
            # self.history_id = generateFormattedUUID()
            # Use standard UUID for now
            self.history_id = str(uuid.uuid4())
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'history'
        ordering = ['-time']
        verbose_name = "History"
        verbose_name_plural = "History"

    def __str__(self):
        return f"{self.user.email} - {self.action} - {self.title}"


class Category(models.Model):
    category_id = models.UUIDField(primary_key=True, editable=False)
    name = models.CharField(max_length=100, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        # Custom validation to prevent name starting with a number
        if self.name and self.name[0].isdigit():
            raise ValidationError({'name': 'Category name cannot start with a number.'})
            
        # Custom validation for case-insensitive unique name
        if self.name:
            existing_categories = Category.objects.filter(name__iexact=self.name)
            if self.pk:
                existing_categories = existing_categories.exclude(pk=self.pk)
            if existing_categories.exists():
                raise ValidationError({'name': 'Category with this name already exists.'})

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.category_id:
            # Generate formatted UUID directly - no conversion needed
            # self.category_id = generateFormattedUUID()
            # Use standard UUID for now
            self.category_id = str(uuid.uuid4())
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'category'
        ordering = ['name']

class Task(models.Model):
    task_id = models.UUIDField(primary_key=True, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=1, default='N', choices=[('Y', 'Yes'), ('N', 'No')])
    is_uploaded = models.CharField(max_length=1, default='N', choices=[('Y', 'Yes'), ('N', 'No')])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Foreign keys
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='tasks')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')

    def clean(self):
        # Custom validation to prevent title starting with a number
        if self.title and self.title[0].isdigit():
            raise ValidationError({'title': 'Task title cannot start with a number.'})

        # Custom validation for case-insensitive unique title per user

        if self.title:
            # Only check for duplicates if user is set
            if self.user:
                existing_tasks = Task.objects.filter(title__iexact=self.title, user=self.user)
                if self.pk:
                    existing_tasks = existing_tasks.exclude(pk=self.pk)
                if existing_tasks.exists():
                    raise ValidationError({'title': 'Task with this title already exists.'})

        # Validation for completed field - only Y or N allowed
        if self.completed and self.completed.upper() not in ['Y', 'N']:
            raise ValidationError({'completed': 'Completed must be either Y or N.'})
        # Remove target_date validation - Django's DateField handles this properly
        
    def __str__(self):
        return self.title

    def pre_save(self, model_instance, add):
        value = super().pre_save(model_instance, add)
        # Convert UUID with hyphens to formatted format
        # if value and '-' in str(value)
        #     return str(value).replace('-', '').upper
        return value

    def save(self, *args, **kwargs):
        # Generate formatted UUID for new tasks
        if not self.task_id:
            # self.task_id = generateFormattedUUID()
            # Use standard UUID for now
            self.task_id = str(uuid.uuid4())
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'task'
        ordering = ['-created_at']