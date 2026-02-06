from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from datetime import date
from .models import Task, User, Category, History


# ----------------- History Serializer -----------------
class HistorySerializer(serializers.ModelSerializer):
    history_id = serializers.SerializerMethodField()
    user_id = serializers.SerializerMethodField()

    class Meta:
        model = History
        fields = ['history_id', 'user_id', 'action', 'title', 'time']

    def get_history_id(self, obj):
        return str(obj.history_id)

    def get_user_id(self, obj):
        return str(obj.user.user_id)


# ----------------- User Serializer -----------------
class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    user_id = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['user_id', 'email', 'password', 'first_name', 'last_name', 'full_name', 'created_at', 'updated_at']
        # Make password write-only
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def get_user_id(self, obj):
        return str(obj.user_id)

    def validate_name_field(self, value, field_name):
        # Custom validation to prevent numbers in names
        if any(char.isdigit() for char in value):
            raise serializers.ValidationError(f'{field_name} cannot contain numbers.')
        return value

    def validate_first_name(self, value):
        return self.validate_name_field(value, 'First name')

    def validate_last_name(self, value):
        return self.validate_name_field(value, 'Last name')

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()

    def create(self, validated_data):
        # Hash the password before saving
        if 'password' in validated_data:
            validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)

# ----------------- Category Serializer -----------------
class CategorySerializer(serializers.ModelSerializer):
    category_id = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['category_id', 'name', 'created_at', 'updated_at']

    def get_category_id(self, obj):
        return str(obj.category_id)

    def validate_name(self, value):
        # Custom validation to prevent name starting with a number
        if value and value[0].isdigit():
            raise serializers.ValidationError('Category name cannot start with a number.')
        
        # Custom validation for case-insensitive unique name
        if Category.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError('Category with this name already exists.')
        return value

# ----------------- Task Serializer -----------------
class TaskSerializer(serializers.ModelSerializer):
    # Write-only input for creation/update with custom field names
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False, allow_null=True, source='user')
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), required=False, allow_null=True, source='category')
    category_name = serializers.SerializerMethodField()
    target_date = serializers.DateField(required=False, allow_null=True)
    status = serializers.CharField(required=False, allow_blank=True)  # This is now the Y/N field (renamed from completed)
    task_id = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = ['task_id', 'title', 'description', 'target_date', 'status', 'created_at', 'updated_at', 'user_id', 'category_id', 'category_name', 'is_uploaded']

    def get_task_id(self, obj):
        return str(obj.task_id)
    
    def get_category_name(self, obj):
        return obj.category.name if obj.category else None

    def validate_user_id(self, value):
        # Handle empty string case - allow null for user_id
        if value == "" or value is None:
            return None  # Allow empty user_id (null)
        return value

    def validate_category_id(self, value):
        # Handle empty string case - allow null for category_id
        if value == "" or value is None:
            return None  # Allow empty category_id (null)
        
        # Debug logging to see what value is being received
        print(f"DEBUG: validate_category_id received: {value} (type: {type(value)})")
        
        return value

    def validate_title(self, value):
        # Custom validation to prevent title starting with a number
        if value and value[0].isdigit():
            raise serializers.ValidationError('Task title cannot start with a number.')
        
        # Check if updating with same title - remove this check to allow all updates
        # if self.instance and hasattr(self.instance, 'title') and self.instance.title == value:
        #     raise serializers.ValidationError('You cannot update with the same details.')
        
        # Custom validation for case-insensitive unique title per user (exclude current task)
        queryset = Task.objects.filter(title__iexact=value)
        
        # If we have a user context, filter by user
        if hasattr(self, 'initial_data') and 'user_id' in self.initial_data:
            queryset = queryset.filter(user_id=self.initial_data['user_id'])
        elif self.instance and hasattr(self.instance, 'user') and self.instance.user:
            queryset = queryset.filter(user=self.instance.user)
        
        if self.instance and self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError('Task with this title already exists.')
        return value

    def validate_completed(self, value):
        # Handle empty string case - default to 'N'
        if value == "" or value is None:
            return 'N'  # Default to 'N' for empty/null
        
        # Convert to uppercase and validate
        value = value.upper()
        if value not in ['Y', 'N']:
            raise serializers.ValidationError('Completed must be either Y or N.')
        return value

    def validate_status(self, value):
        # Handle empty string case - default to 'N'
        if value == "" or value is None:
            return 'N'  # Default to 'N' for empty/null
        
        # Convert to uppercase and validate
        value = value.upper()
        if value not in ['Y', 'N']:
            raise serializers.ValidationError('Status must be either Y or N.')
        return value

    def validate_target_date(self, value):
        from datetime import date
        
        # If empty or blank, default to today's date
        if value == '' or value is None:
            return date.today()
        
        # If it's already a date object, return it as-is
        if isinstance(value, date):
            return value
        
        # If it's a string, validate and convert it
        try:
            from datetime import datetime
            return datetime.strptime(value, '%Y-%m-%d').date()
        except ValueError:
            raise serializers.ValidationError('Date has wrong format. Use one of these formats instead: YYYY-MM-DD.')

    def validate_is_uploaded(self, value):
        # Handle empty string case - default to 'N'
        if value == "" or value is None:
            return 'N'  # Default to 'N' for empty/null
        
        # Convert to uppercase and validate
        value = value.upper()
        if value not in ['Y', 'N']:
            raise serializers.ValidationError('Is_uploaded must be either Y or N.')
        return value

# ----------------- User With Tasks Serializer -----------------
class UserWithTasksSerializer(serializers.ModelSerializer):
    tasks = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()
    user_id = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['user_id', 'email', 'first_name', 'last_name', 'full_name', 'tasks', 'created_at', 'updated_at']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def get_user_id(self, obj):
        return str(obj.user_id)

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()

    def get_tasks(self, obj):
        tasks = obj.tasks.all()
        return [{
            'task_id': str(task.task_id),
            'title': task.title,
            'description': task.description,
            'category_name': task.category.name if task.category else None,
            'category_id': str(task.category.category_id) if task.category else None,            'target_date': task.target_date.isoformat() if task.target_date else None,
            'completed': task.completed,
            'created_at': task.created_at,
            'updated_at': task.updated_at
        } for task in tasks]

# ----------------- Category With Tasks Serializer -----------------
class CategoryWithTasksSerializer(serializers.ModelSerializer):
    tasks = serializers.SerializerMethodField()
    category_id = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['category_id', 'name', 'tasks', 'created_at', 'updated_at']

    def get_category_id(self, obj):
        return str(obj.category_id)

    def get_tasks(self, obj):
        tasks = obj.tasks.all()
        return [{
            'task_id': str(task.task_id),
            'title': task.title,
            'description': task.description,
            'user_id': str(task.user.user_id) if task.user else None,
            'target_date': task.target_date.isoformat() if task.target_date else None,
            'completed': task.completed
        } for task in tasks]

