# test_app.py
import unittest
from app import app
from models import db, User

# Use a separate test database
app.config['SQLALCHEMY_DATABASE_URI'] = "postgresql:///users_test"
app.config['TESTING'] = True
app.config['DEBUG_TB_HOSTS'] = ['dont-show-debug-toolbar']

db.drop_all()
db.create_all()

class UserRoutesTestCase(unittest.TestCase):
    """Tests for user routes."""

    def setUp(self):
        """Clean up any existing users and add a sample user."""
        User.query.delete()

        user = User(first_name="Test", last_name="User", image_url=None)
        db.session.add(user)
        db.session.commit()

        self.user_id = user.id
        self.client = app.test_client()

    def tearDown(self):
        """Clean up fouled transactions."""
        db.session.rollback()

    def test_list_users(self):
        """Test /users shows list of users"""
        with self.client as client:
            resp = client.get("/users")
            html = resp.get_data(as_text=True)

            self.assertEqual(resp.status_code, 200)
            self.assertIn("Test User", html)

    def test_show_user(self):
        """Test /users/<id> shows detail page"""
        with self.client as client:
            resp = client.get(f"/users/{self.user_id}")
            html = resp.get_data(as_text=True)

            self.assertEqual(resp.status_code, 200)
            self.assertIn("Test User", html)

    def test_add_user(self):
        """Test creating a new user via POST"""
        with self.client as client:
            d = {"first_name": "Jane", "last_name": "Doe", "image_url": ""}
            resp = client.post("/users/new", data=d, follow_redirects=True)
            html = resp.get_data(as_text=True)

            self.assertEqual(resp.status_code, 200)
            self.assertIn("Jane Doe", html)

    def test_edit_user(self):
        """Test editing a user"""
        with self.client as client:
            d = {"first_name": "Updated", "last_name": "Name", "image_url": ""}
            resp = client.post(f"/users/{self.user_id}/edit", data=d, follow_redirects=True)
            html = resp.get_data(as_text=True)

            self.assertEqual(resp.status_code, 200)
            self.assertIn("Updated Name", html)

    def test_delete_user(self):
        """Test deleting a user"""
        with self.client as client:
            resp = client.post(f"/users/{self.user_id}/delete", follow_redirects=True)
            html = resp.get_data(as_text=True)

            self.assertEqual(resp.status_code, 200)
            self.assertNotIn("Test User", html)


if __name__ == "__main__":
    unittest.main()
