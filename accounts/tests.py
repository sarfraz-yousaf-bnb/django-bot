from django.test import TestCase
from django.contrib.auth.models import User
from .models import UserProfile


class UserProfileTestCase(TestCase):
    """Test cases for user profile model"""
    
    def setUp(self):
        """Create a test user"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_user_profile_created_on_user_creation(self):
        """Test that UserProfile is automatically created when a User is created"""
        self.assertTrue(hasattr(self.user, 'profile'))
        self.assertIsInstance(self.user.profile, UserProfile)
    
    def test_user_profile_default_values(self):
        """Test that UserProfile has correct default values"""
        profile = self.user.profile
        self.assertEqual(profile.bio, '')
        self.assertFalse(profile.is_email_verified)
        self.assertEqual(profile.avatar, 'avatars/default.png')
