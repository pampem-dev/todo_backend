from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt
from datetime import date
from ..models import Task, History
from ..serializers import TaskSerializer
from ..utils import JWTAuthentication

# ---------------- TASKS ----------------

@api_view(["GET"])
@authentication_classes([JWTAuthentication])
def get_all_tasks(request, format=None):
    """Get all tasks for the authenticated user"""
    try:
        tasks = Task.objects.filter(user=request.user)
        serializer = TaskSerializer(tasks, many=True)
        return Response({
            'response': 'success',
            'data': serializer.data,
            'message': 'Tasks retrieved successfully'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error retrieving tasks: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@authentication_classes([JWTAuthentication])
def create_task(request, format=None):
    """Create a new task for the authenticated user"""
    try:
        # Set the user to the authenticated user
        request.data['user_id'] = request.user.user_id
        
        # Handle empty strings by converting them to None for target_date
        if 'target_date' in request.data and request.data['target_date'] == '':
            request.data['target_date'] = None
        
        # If target_date is not provided at all, set it to today's date
        if 'target_date' not in request.data:
            request.data['target_date'] = date.today()
        
        serializer = TaskSerializer(data=request.data)
        if serializer.is_valid():
            task = serializer.save()
            
            # Create history entry for task creation
            History.objects.create(
                user=request.user,
                action='added',
                title=task.title
            )
            
            return Response({
                'response': 'success',
                'data': TaskSerializer(task).data,
                'message': 'Task created successfully'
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
                    elif "required" in error.lower():
                        error_messages.append(f"{field.capitalize()} is required.")
                    else:
                        error_messages.append(error)
            
            return Response({
                'response': 'warning',
                'data': None,
                'message': ', '.join(error_messages)
            }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error creating task: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@authentication_classes([JWTAuthentication])
def update_task(request, format=None):
    try:
        # Debug logging to see what's being received
        print(f"DEBUG: Request method: {request.method}")
        print(f"DEBUG: Request content type: {request.content_type}")
        print(f"DEBUG: Request headers: {dict(request.headers)}")
        print(f"DEBUG: Request body: {request.body}")
        print(f"DEBUG: Request data: {request.data}")
        print(f"DEBUG: Request POST: {request.POST}")
        
        # Get task_id from request body
        task_id = request.data.get('task_id')
        print(f"DEBUG: Extracted task_id: {task_id}")
        
        if not task_id:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Task_id is required.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate task_id UUID format first
        try:
            import uuid
            uuid.UUID(task_id)
        except ValueError:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Invalid task ID format'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Now try to get the task
        try:
            task = Task.objects.get(task_id=task_id)
        except Task.DoesNotExist:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Task not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Update task with provided data (excluding task_id)
        update_data = request.data.copy()
        update_data.pop('task_id', None)
        
        # Ensure category_id is included if task has a category but it's not in update_data
        if task.category and 'category_id' not in update_data:
            update_data['category_id'] = task.category.category_id
        
        # Check if any update data was provided
        if not update_data:
            return Response({
                'response': 'warning',
                'data': None,
                'message': 'No update data provided.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = TaskSerializer(task, data=update_data, partial=True)
        
        if serializer.is_valid():
            print(f"DEBUG: Serializer is valid, proceeding with update")
            # Get old data before update
            old_data = TaskSerializer(task).data
            
            updated_task = serializer.save()
            print(f"DEBUG: Task saved successfully: {updated_task.title}")
            
            # Get new data after update
            new_data = TaskSerializer(updated_task).data
            
            # Determine what changed and create descriptive history title
            changes = []
            if 'title' in update_data and old_data['title'] != new_data['title']:
                old_title = old_data['title']
                new_title = new_data['title']
                changes.append(f"{updated_task.title} changed title from '{old_title}' to '{new_title}'")
            
            if 'description' in update_data and (old_data['description'] or '') != (new_data['description'] or ''):
                old_desc = old_data['description'] or '(empty)'
                new_desc = new_data['description'] or '(empty)'
                changes.append(f"{updated_task.title} changed description from '{old_desc}' to '{new_desc}'")
            
            if 'completed' in update_data and old_data['completed'] != new_data['completed']:
                if update_data['completed'] == 'Y':
                    changes.append(f"{updated_task.title} is completed")
                else:
                    changes.append(f"{updated_task.title} is uncompleted")
            
            if 'status' in update_data and old_data['status'] != new_data['status']:
                if new_data['status'] == 'Y':
                    changes.append(f"{updated_task.title} is completed")
                else:
                    changes.append(f"{updated_task.title} is uncompleted")
            
            if 'category_id' in update_data and old_data.get('category_name') != new_data.get('category_name'):
                old_cat = old_data.get('category_name') or '(none)'
                new_cat = new_data.get('category_name') or '(none)'
                changes.append(f"{updated_task.title} changed category from '{old_cat}' to '{new_cat}'")
            
            if 'target_date' in update_data and old_data.get('target_date') != new_data.get('target_date'):
                old_date = old_data.get('target_date') or '(no date)'
                new_date = new_data.get('target_date') or '(no date)'
                changes.append(f"{updated_task.title} changed due date from '{old_date}' to '{new_date}'")
            
            # Create descriptive title for history (truncate if too long)
            if changes:
                history_title = "; ".join(changes)
                # Truncate to prevent database errors (History.title max length is 200)
                if len(history_title) > 196:
                    history_title = history_title[:196] + "..."
            else:
                history_title = updated_task.title
            
            # Determine the specific action based on what changed
            action = 'updated'  # default for general updates
            if 'status' in update_data:
                if update_data['status'] == 'Y':
                    action = 'completed'
                else:
                    action = 'uncompleted'
            
            print(f"DEBUG: Action determined: {action}")
            print(f"DEBUG: History title: {history_title}")
            # Create history entry for task update
            try:
                history_entry = History.objects.create(
                    user=request.user,
                    action=action,
                    title=history_title
                )
                print(f"DEBUG: History entry created successfully: {history_entry.history_id}")
            except Exception as e:
                print(f"DEBUG: Error creating history entry: {e}")
                # Don't fail the whole update if history creation fails
                print("DEBUG: Task updated but history creation failed")
            
            return Response({
                'response': 'success',
                'data': {
                    'old': old_data,
                    'new': new_data
                },
                'message': 'Task updated successfully'
            })
        else:
            print(f"DEBUG: Serializer validation failed: {serializer.errors}")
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
                    elif "is not a valid choice" in error.lower():
                        if field == 'status':
                            error_messages.append("Status must be Y or N.")
                        elif field == 'user_id':
                            error_messages.append("User_id must be a valid user UUID or null.")
                        elif field == 'category_id':
                            error_messages.append("Category_id must be a valid category UUID.")
                        else:
                            error_messages.append(f"{field.capitalize()} is required.")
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
            'message': f'Error updating task: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@authentication_classes([JWTAuthentication])
@csrf_exempt
def delete_task(request, format=None):
    try:
        # Get task_id from request body
        task_id = request.data.get('task_id')
        if not task_id:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Task_id is required.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate task_id UUID format first
        try:
            import uuid
            uuid.UUID(task_id)
        except ValueError:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Invalid task ID format'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Now try to get the task
        try:
            task = Task.objects.get(task_id=task_id)
        except Task.DoesNotExist:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Task not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Store task title for history before deletion
        task_title = task.title
        
        # Delete the task
        task.delete()
        
        # Create history entry for task deletion
        History.objects.create(
            user=request.user,
            action='deleted',
            title=task_title
        )
        
        return Response({
            'response': 'success',
            'data': None,
            'message': 'Task deleted successfully'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error deleting task: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@csrf_exempt
def delete_all_tasks(request, format=None):
    try:
        # Get count before deletion
        task_count = Task.objects.count()
        
        if task_count == 0:
            return Response({
                'response': 'warning',
                'data': None,
                'message': 'Not found.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Delete all tasks
        Task.objects.all().delete()
        
        return Response({
            'response': 'success',
            'data': None,
            'message': f'Successfully deleted {task_count} task(s).'
        }, status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error deleting all tasks: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)