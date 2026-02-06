from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt
from ..models import History, User
from ..serializers import HistorySerializer
from ..utils import JWTAuthentication
import uuid

@api_view(["GET"])
@authentication_classes([JWTAuthentication])
def get_history(request, format=None):
    """Get history for current authenticated user"""
    try:
        history = History.objects.filter(user=request.user)
        serializer = HistorySerializer(history, many=True)
        return Response({
            'response': 'success',
            'data': serializer.data,
            'message': 'History retrieved successfully'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error retrieving history: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(["DELETE"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def clear_history(request, format=None):
    """Clear all history for current authenticated user"""
    try:
        deleted_count = History.objects.filter(user=request.user).count()
        History.objects.filter(user=request.user).delete()
        
        return Response({
            'response': 'success',
            'data': None,
            'message': f'Cleared {deleted_count} history entries'
        }, status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error clearing history: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(["DELETE"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def delete_history_item(request, history_id, format=None):
    """Delete specific history item"""
    try:
        # Validate UUID format
        try:
            uuid.UUID(history_id)
        except ValueError:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'Invalid UUID format'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        history_item = History.objects.filter(
            history_id=history_id, 
            user=request.user
        ).first()
        
        if not history_item:
            return Response({
                'response': 'error',
                'data': None,
                'message': f'History item with id {history_id} not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        history_item.delete()
        
        return Response({
            'response': 'success',
            'data': None,
            'message': f'History item with id {history_id} deleted'
        }, status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error deleting history item: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(["DELETE"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def delete_history_batch(request, format=None):
    """Delete multiple history items"""
    try:
        history_ids = request.data.get('history_ids', [])
        if not history_ids:
            return Response({
                'response': 'error',
                'data': None,
                'message': 'history_ids is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate UUID formats
        for history_id in history_ids:
            try:
                uuid.UUID(history_id)
            except ValueError:
                return Response({
                    'response': 'error',
                    'data': None,
                    'message': f'Invalid UUID format: {history_id}'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        deleted_count = History.objects.filter(
            history_id__in=history_ids,
            user=request.user
        ).count()
        
        History.objects.filter(
            history_id__in=history_ids,
            user=request.user
        ).delete()
        
        return Response({
            'response': 'success',
            'data': None,
            'message': f'Deleted {deleted_count} history items'
        }, status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({
            'response': 'error',
            'data': None,
            'message': f'Error deleting history batch: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)
