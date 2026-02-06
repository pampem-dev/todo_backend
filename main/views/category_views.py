from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
import uuid
from ..models import Category, Task
from ..serializers import CategorySerializer, CategoryWithTasksSerializer


# ---------------- CATEGORIES ----------------

@api_view(["POST"])
@csrf_exempt
def delete_all_categories(request, format=None):
    try:
        # Get count before deletion
        category_count = Category.objects.count()
        
        if category_count == 0:
            return Response({
                'response': 'warning',
                'data': None,
                'message': 'Not found.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Delete all categories
        Category.objects.all().delete()
        
        return Response({
            'response': 'success',
            'data': None,
            'message': f'Successfully deleted {category_count} categor(ies).'
        }, status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error deleting all categories: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@csrf_exempt
@authentication_classes([])
@permission_classes([])
def get_all_categories(request, format=None):
    try:
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response({
            'response': 'success',
            'data': serializer.data,
            'message': 'All categories retrieved successfully'
        })
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error retrieving categories: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@csrf_exempt
@authentication_classes([])
@permission_classes([])
def create_category(request, format=None):
    try:
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            category = serializer.save()
            return Response({
                'response': 'success',
                'data': CategorySerializer(category).data,
                'message': 'Category created successfully'
            }, status=status.HTTP_201_CREATED)
        else:
            # Format validation errors into message string
            error_messages = []
            for field, errors in serializer.errors.items():
                for error in errors:
                    if "may not be null" in error.lower():
                        error_messages.append(f"{field.capitalize()} is required.")
                    elif "may not be blank" in error.lower():
                        error_messages.append(f"{field.capitalize()} is required.")
                    elif "is not a valid uuid" in error.lower():
                        error_messages.append(f"{field.capitalize()} is not a valid UUID.")
                    elif "required" in error.lower():
                        error_messages.append(f"{field.capitalize()} is required.")
                    else:
                        error_messages.append(error)
            
            return Response({
                'response': 'warning',
                'data': None,
                'message': ' '.join(error_messages)
            }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error creating category: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@csrf_exempt
@authentication_classes([])
@permission_classes([])
def delete_category(request, format=None):
    try:
        # Get category name from request body
        category_name = request.data.get('name')
        if not category_name:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Category name is required.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Try to find the category
        try:
            category = Category.objects.get(name=category_name)
            category_name_display = category.name  # Get the actual name from DB
            
            # Update all tasks that reference this category to set category to NULL
            tasks_updated = Task.objects.filter(category=category).update(category=None)
            
            # Now delete the category
            category.delete()
            
            return Response({
                'response': 'success',
                'data': None,
                'message': f'Category "{category_name_display}" deleted successfully. {tasks_updated} task(s) updated.'
            }, status=status.HTTP_200_OK)
        except Category.DoesNotExist:
            return Response({
                'response': 'error',
                'data': None,
                'message': f'Category "{category_name}" not found'
            }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error deleting category: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@csrf_exempt
def get_category_with_tasks(request, format=None):
    try:
        # Get category_id from request body
        category_id = request.data.get('category_id')
        if not category_id:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Category is required.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate UUID format first
        try:
            uuid.UUID(category_id)
        except ValueError:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Invalid UUID format'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Now try to get the category
        try:
            category = Category.objects.get(category_id=category_id)
        except Category.DoesNotExist:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Category not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = CategoryWithTasksSerializer(category)
        return Response({
            'response': 'success',
            'data': serializer.data,
            'message': 'Category\'s tasks retrieved successfully'
        })
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error retrieving category and tasks: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)