from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import date, timedelta
from .models import Organization, Project, Task, TaskComment


class OrganizationModelTest(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )

    def test_organization_creation(self):
        """Test organization creation with required fields"""
        self.assertEqual(self.org.name, "Test Organization")
        self.assertEqual(self.org.slug, "test-org")
        self.assertEqual(self.org.contact_email, "test@example.com")
        self.assertIsNotNone(self.org.created_at)
        self.assertIsNotNone(self.org.updated_at)

    def test_organization_string_representation(self):
        """Test organization string representation"""
        self.assertEqual(str(self.org), "Test Organization")

    def test_organization_ordering(self):
        """Test organization ordering by ID (default Django ordering)"""
        org2 = Organization.objects.create(
            name="Second Org",
            slug="second-org",
            contact_email="second@example.com"
        )
        orgs = Organization.objects.all().order_by('id')
        self.assertEqual(orgs[0], self.org)  # First created (lower ID)
        self.assertEqual(orgs[1], org2)      # Second created (higher ID)


class ProjectModelTest(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        self.project = Project.objects.create(
            organization=self.org,
            name="Test Project",
            description="A test project",
            status="ACTIVE",
            due_date=date.today() + timedelta(days=30)
        )

    def test_project_creation(self):
        """Test project creation with required fields"""
        self.assertEqual(self.project.name, "Test Project")
        self.assertEqual(self.project.organization, self.org)
        self.assertEqual(self.project.status, "ACTIVE")
        self.assertEqual(self.project.description, "A test project")
        self.assertIsNotNone(self.project.due_date)

    def test_project_string_representation(self):
        """Test project string representation"""
        self.assertEqual(str(self.project), "Test Organization - Test Project")

    def test_project_task_count_properties(self):
        """Test project computed properties"""
        # Create some tasks
        Task.objects.create(
            project=self.project,
            title="Task 1",
            status="TODO"
        )
        Task.objects.create(
            project=self.project,
            title="Task 2",
            status="DONE"
        )
        Task.objects.create(
            project=self.project,
            title="Task 3",
            status="DONE"
        )

        self.assertEqual(self.project.task_count, 3)
        self.assertEqual(self.project.completed_tasks_count, 2)
        self.assertEqual(self.project.completion_rate, 66.7)

    def test_project_ordering(self):
        """Test project ordering by creation date (most recent first)"""
        import time
        time.sleep(0.001)  # Small delay to ensure different timestamps
        project2 = Project.objects.create(
            organization=self.org,
            name="Second Project",
            status="ACTIVE"
        )
        projects = Project.objects.all().order_by('-created_at')
        self.assertEqual(projects[0], project2)  # Most recent first
        self.assertEqual(projects[1], self.project)


class TaskModelTest(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        self.project = Project.objects.create(
            organization=self.org,
            name="Test Project",
            status="ACTIVE"
        )
        self.task = Task.objects.create(
            project=self.project,
            title="Test Task",
            description="A test task",
            status="TODO",
            priority="MEDIUM",
            assignee_email="assignee@example.com",
            due_date=timezone.now() + timedelta(days=7)
        )

    def test_task_creation(self):
        """Test task creation with required fields"""
        self.assertEqual(self.task.title, "Test Task")
        self.assertEqual(self.task.project, self.project)
        self.assertEqual(self.task.status, "TODO")
        self.assertEqual(self.task.priority, "MEDIUM")
        self.assertEqual(self.task.assignee_email, "assignee@example.com")
        self.assertIsNotNone(self.task.due_date)

    def test_task_string_representation(self):
        """Test task string representation"""
        self.assertEqual(str(self.task), "Test Project - Test Task")

    def test_task_organization_property(self):
        """Test task organization property"""
        self.assertEqual(self.task.organization, self.org)

    def test_task_ordering(self):
        """Test task ordering by priority, due date, and creation date"""
        task2 = Task.objects.create(
            project=self.project,
            title="High Priority Task",
            priority="HIGH"
        )
        tasks = Task.objects.all()
        self.assertEqual(tasks[0], task2)  # Higher priority first
        self.assertEqual(tasks[1], self.task)


class TaskCommentModelTest(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        self.project = Project.objects.create(
            organization=self.org,
            name="Test Project",
            status="ACTIVE"
        )
        self.task = Task.objects.create(
            project=self.project,
            title="Test Task",
            status="TODO"
        )
        self.comment = TaskComment.objects.create(
            task=self.task,
            content="A test comment",
            author_email="commenter@example.com"
        )

    def test_comment_creation(self):
        """Test comment creation with required fields"""
        self.assertEqual(self.comment.content, "A test comment")
        self.assertEqual(self.comment.task, self.task)
        self.assertEqual(self.comment.author_email, "commenter@example.com")
        self.assertIsNotNone(self.comment.created_at)

    def test_comment_string_representation(self):
        """Test comment string representation"""
        self.assertEqual(str(self.comment), "Comment by commenter@example.com on Test Task")

    def test_comment_organization_property(self):
        """Test comment organization property"""
        self.assertEqual(self.comment.organization, self.org)

    def test_comment_ordering(self):
        """Test comment ordering by creation date (most recent first)"""
        import time
        time.sleep(0.001)  # Small delay to ensure different timestamps
        comment2 = TaskComment.objects.create(
            task=self.task,
            content="Second comment",
            author_email="commenter2@example.com"
        )
        comments = TaskComment.objects.all().order_by('-created_at')
        self.assertEqual(comments[0], comment2)  # Most recent first
        self.assertEqual(comments[1], self.comment)


class ModelValidationTest(TestCase):
    def test_organization_name_min_length(self):
        """Test organization name minimum length validation"""
        with self.assertRaises(ValidationError):
            org = Organization(
                name="A",  # Too short
                slug="test",
                contact_email="test@example.com"
            )
            org.full_clean()

    def test_project_name_min_length(self):
        """Test project name minimum length validation"""
        org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        with self.assertRaises(ValidationError):
            project = Project(
                organization=org,
                name="AB",  # Too short
                status="ACTIVE"
            )
            project.full_clean()

    def test_task_title_min_length(self):
        """Test task title minimum length validation"""
        org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        project = Project.objects.create(
            organization=org,
            name="Test Project",
            status="ACTIVE"
        )
        with self.assertRaises(ValidationError):
            task = Task(
                project=project,
                title="AB",  # Too short
                status="TODO"
            )
            task.full_clean()

    def test_comment_content_min_length(self):
        """Test comment content minimum length validation"""
        org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        project = Project.objects.create(
            organization=org,
            name="Test Project",
            status="ACTIVE"
        )
        task = Task.objects.create(
            project=project,
            title="Test Task",
            status="TODO"
        )
        with self.assertRaises(ValidationError):
            comment = TaskComment(
                task=task,
                content="",  # Empty content
                author_email="commenter@example.com"
            )
            comment.full_clean()


class ModelRelationshipsTest(TestCase):
    def test_organization_project_relationship(self):
        """Test organization to project relationship"""
        org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        project = Project.objects.create(
            organization=org,
            name="Test Project",
            status="ACTIVE"
        )
        
        self.assertEqual(org.projects.count(), 1)
        self.assertEqual(org.projects.first(), project)

    def test_project_task_relationship(self):
        """Test project to task relationship"""
        org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        project = Project.objects.create(
            organization=org,
            name="Test Project",
            status="ACTIVE"
        )
        task = Task.objects.create(
            project=project,
            title="Test Task",
            status="TODO"
        )
        
        self.assertEqual(project.tasks.count(), 1)
        self.assertEqual(project.tasks.first(), task)

    def test_task_comment_relationship(self):
        """Test task to comment relationship"""
        org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        project = Project.objects.create(
            organization=org,
            name="Test Project",
            status="ACTIVE"
        )
        task = Task.objects.create(
            project=project,
            title="Test Task",
            status="TODO"
        )
        comment = TaskComment.objects.create(
            task=task,
            content="Test comment",
            author_email="commenter@example.com"
        )
        
        self.assertEqual(task.comments.count(), 1)
        self.assertEqual(task.comments.first(), comment)

    def test_cascade_deletion(self):
        """Test cascade deletion behavior"""
        org = Organization.objects.create(
            name="Test Organization",
            slug="test-org",
            contact_email="test@example.com"
        )
        project = Project.objects.create(
            organization=org,
            name="Test Project",
            status="ACTIVE"
        )
        task = Task.objects.create(
            project=project,
            title="Test Task",
            status="TODO"
        )
        comment = TaskComment.objects.create(
            task=task,
            content="Test comment",
            author_email="commenter@example.com"
        )
        
        # Delete project should cascade to tasks and comments
        project.delete()
        self.assertEqual(Task.objects.count(), 0)
        self.assertEqual(TaskComment.objects.count(), 0)
        
        # Delete organization should cascade to projects
        org.delete()
        self.assertEqual(Project.objects.count(), 0)
