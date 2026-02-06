from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import check_password
import uuid
from ..models import User, Task
from ..serializers import UserSerializer, UserWithTasksSerializer
from ..utils import create_access_token, JWTAuthentication

# ---------------- AUTHENTICATION ----------------

@api_view(["GET", "POST"])
@authentication_classes([])
@permission_classes([])
def login_user(request, format=None):
    if request.method == 'GET':
        return render(request, 'authentication/login.html')
    elif request.method == 'POST':
        email = request.data.get('email')
        password = request.data.get('password')
        
        try:
            user = User.objects.get(email=email)
            # Check hashed password
            if check_password(password, user.password):
                # Update last login manually
                from django.utils import timezone
                user.last_login = timezone.now()
                user.save()
                
                # Create JWT token
                access_token = create_access_token(str(user.user_id))
                return Response({
                    'response': 'success',
                    'data': {
                        'access_token': access_token,
                        'token_type': 'bearer',
                        'user_id': str(user.user_id).replace('-', '').upper(),
                        'email': user.email,
                        'first_name': user.first_name,
                        'last_name': user.last_name,
                        'full_name': f"{user.first_name} {user.last_name}".strip()
                    },
                    'message': 'Login Successful'
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'response': 'warning',
                    'data': None,
                    'message': 'Invalid Credentials'
                }, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'User not found'
            }, status=status.HTTP_404_NOT_FOUND)


@api_view(["GET"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def get_current_user(request, format=None):
    """Get current authenticated user information"""
    serializer = UserSerializer(request.user)
    return Response({
        'response': 'success',
        'data': serializer.data,
        'message': 'Current user retrieved successfully'
    }, status=status.HTTP_200_OK)


@api_view(["GET", "POST"])
@authentication_classes([])
@permission_classes([])
def register_user(request, format=None):
    if request.method == 'GET':
        return render(request, 'authentication/register.html')
    elif request.method == 'POST':
        serializer = UserSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            
            # Create JWT token for the newly registered user
            access_token = create_access_token(str(user.user_id))
            
            return Response({
                'response': 'success',
                'data': {
                    **UserSerializer(user).data,
                    'access_token': access_token,
                    'token_type': 'bearer'
                },
                'message': 'Registration successful'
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


# ---------------- USERS ----------------

@api_view(["POST"])
@csrf_exempt
def delete_all_users(request, format=None):
    try:
        # Get count before deletion
        user_count = User.objects.count()
        
        if user_count == 0:
            return Response({
                'response': 'warning',
                'data': None,
                'message': 'Not found.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Delete all users
        User.objects.all().delete()
        
        return Response({
            'response': 'success',
            'data': None,
            'message': f'Successfully deleted {user_count} user(s).'
        }, status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error deleting all users: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@csrf_exempt
def get_all_users(request, format=None):
    try:
        users = User.objects.all()
        serializer = UserWithTasksSerializer(users, many=True)
        return Response({
            'response': 'success',
            'data': serializer.data,
            'message': 'All users retrieved successfully'
        })
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error retrieving users: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@csrf_exempt
def get_user_with_tasks(request, format=None):
    try:
        # Get user_id from request body
        user_id = request.data.get('user_id')
        if not user_id:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'User_id is required.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate UUID format first
        try:
            uuid.UUID(user_id)
        except ValueError:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Invalid UUID format'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Now try to get the user
        try:
            user = User.objects.get(user_id=user_id)
        except User.DoesNotExist:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'User not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = UserWithTasksSerializer(user)
        return Response({
            'response': 'success',
            'data': serializer.data,
            'message': 'User\'s tasks retrieved successfully'
        })
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error retrieving user and tasks: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)