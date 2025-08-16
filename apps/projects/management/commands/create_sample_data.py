from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from apps.projects.models import Organization, Project, Task, TaskComment


class Command(BaseCommand):
    help = 'Create sample data for the project management system'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create sample organization
        org, created = Organization.objects.get_or_create(
            slug='supafunnel',
            defaults={
                'name': 'Supafunnel',
                'contact_email': 'admin@supafunnel.com'
            }
        )
        if created:
            self.stdout.write(f'Created organization: {org.name}')
        else:
            self.stdout.write(f'Organization already exists: {org.name}')

        # Create diverse sample projects with different scenarios
        projects_data = [
            {
                'name': 'Website Redesign',
                'description': 'Modernize the company website with responsive design and improved UX',
                'status': 'ACTIVE',
                'due_date': timezone.now().date() + timedelta(days=30)
            },
            {
                'name': 'Mobile App Development',
                'description': 'Build a cross-platform mobile application for iOS and Android',
                'status': 'ACTIVE',
                'due_date': timezone.now().date() + timedelta(days=60)
            },
            {
                'name': 'Database Migration',
                'description': 'Migrate from legacy database to new PostgreSQL system',
                'status': 'COMPLETED',
                'due_date': timezone.now().date() - timedelta(days=10)
            },
            {
                'name': 'Marketing Campaign Q4',
                'description': 'Launch holiday marketing campaign across all channels',
                'status': 'ON_HOLD',
                'due_date': timezone.now().date() + timedelta(days=45)
            },
            {
                'name': 'Customer Support Portal',
                'description': 'Develop self-service portal for customer support',
                'status': 'ACTIVE',
                'due_date': timezone.now().date() + timedelta(days=90)
            },
            {
                'name': 'Office Renovation',
                'description': 'Renovate office space for hybrid work environment',
                'status': 'CANCELLED',
                'due_date': timezone.now().date() + timedelta(days=120)
            },
            {
                'name': 'Product Launch - New Feature',
                'description': 'Launch major new feature with marketing support',
                'status': 'ACTIVE',
                'due_date': timezone.now().date() + timedelta(days=25)
            },
            {
                'name': 'Security Audit',
                'description': 'Conduct comprehensive security audit of all systems',
                'status': 'ACTIVE',
                'due_date': timezone.now().date() + timedelta(days=15)
            }
        ]

        for project_data in projects_data:
            project, created = Project.objects.get_or_create(
                organization=org,
                name=project_data['name'],
                defaults=project_data
            )
            if created:
                self.stdout.write(f'Created project: {project.name}')
            else:
                self.stdout.write(f'Project already exists: {project.name}')

        # Create diverse tasks for Website Redesign project
        website_project = Project.objects.get(name='Website Redesign')
        website_tasks = [
            {
                'title': 'Design Homepage Layout',
                'description': 'Create wireframes and mockups for homepage with modern design',
                'status': 'DONE',
                'priority': 'HIGH',
                'assignee_email': 'designer@supafunnel.com',
                'due_date': timezone.now() - timedelta(days=5)
            },
            {
                'title': 'Implement Responsive Design',
                'description': 'Make website mobile-friendly with CSS Grid and Flexbox',
                'status': 'IN_PROGRESS',
                'priority': 'HIGH',
                'assignee_email': 'developer@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=15)
            },
            {
                'title': 'Content Migration',
                'description': 'Move existing content to new structure and optimize for SEO',
                'status': 'TODO',
                'priority': 'MEDIUM',
                'assignee_email': 'content@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=20)
            },
            {
                'title': 'Performance Optimization',
                'description': 'Optimize images, implement lazy loading, and improve Core Web Vitals',
                'status': 'TODO',
                'priority': 'MEDIUM',
                'assignee_email': 'developer@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=25)
            },
            {
                'title': 'User Testing',
                'description': 'Conduct usability testing with target audience',
                'status': 'REVIEW',
                'priority': 'LOW',
                'assignee_email': 'ux@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=10)
            }
        ]

        for task_data in website_tasks:
            task, created = Task.objects.get_or_create(
                project=website_project,
                title=task_data['title'],
                defaults=task_data
            )
            if created:
                self.stdout.write(f'Created task: {task.title}')

        # Create tasks for Mobile App Development
        mobile_project = Project.objects.get(name='Mobile App Development')
        mobile_tasks = [
            {
                'title': 'UI/UX Design',
                'description': 'Design mobile app interface with Material Design principles',
                'status': 'DONE',
                'priority': 'HIGH',
                'assignee_email': 'designer@supafunnel.com',
                'due_date': timezone.now() - timedelta(days=20)
            },
            {
                'title': 'Frontend Development',
                'description': 'Build React Native app with TypeScript',
                'status': 'IN_PROGRESS',
                'priority': 'HIGH',
                'assignee_email': 'developer@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=30)
            },
            {
                'title': 'Backend API Integration',
                'description': 'Connect app to backend services and implement authentication',
                'status': 'IN_PROGRESS',
                'priority': 'HIGH',
                'assignee_email': 'backend@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=25)
            },
            {
                'title': 'Testing & QA',
                'description': 'Perform comprehensive testing on multiple devices',
                'status': 'TODO',
                'priority': 'MEDIUM',
                'assignee_email': 'qa@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=40)
            },
            {
                'title': 'App Store Submission',
                'description': 'Prepare and submit app to Apple App Store and Google Play',
                'status': 'TODO',
                'priority': 'MEDIUM',
                'assignee_email': 'devops@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=50)
            }
        ]

        for task_data in mobile_tasks:
            task, created = Task.objects.get_or_create(
                project=mobile_project,
                title=task_data['title'],
                defaults=task_data
            )
            if created:
                self.stdout.write(f'Created task: {task.title}')

        # Create tasks for Marketing Campaign Q4
        marketing_project = Project.objects.get(name='Marketing Campaign Q4')
        marketing_tasks = [
            {
                'title': 'Campaign Strategy',
                'description': 'Develop comprehensive marketing strategy for holiday season',
                'status': 'DONE',
                'priority': 'HIGH',
                'assignee_email': 'marketing@supafunnel.com',
                'due_date': timezone.now() - timedelta(days=15)
            },
            {
                'title': 'Content Creation',
                'description': 'Create marketing materials, ads, and social media content',
                'status': 'IN_PROGRESS',
                'priority': 'HIGH',
                'assignee_email': 'content@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=20)
            },
            {
                'title': 'Budget Allocation',
                'description': 'Allocate marketing budget across different channels',
                'status': 'TODO',
                'priority': 'URGENT',
                'assignee_email': 'finance@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=5)
            },
            {
                'title': 'Performance Tracking',
                'description': 'Set up analytics and tracking for campaign performance',
                'status': 'TODO',
                'priority': 'MEDIUM',
                'assignee_email': 'analytics@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=10)
            }
        ]

        for task_data in marketing_tasks:
            task, created = Task.objects.get_or_create(
                project=marketing_project,
                title=task_data['title'],
                defaults=task_data
            )
            if created:
                self.stdout.write(f'Created task: {task.title}')

        # Create tasks for Customer Support Portal
        support_project = Project.objects.get(name='Customer Support Portal')
        support_tasks = [
            {
                'title': 'Requirements Gathering',
                'description': 'Collect requirements from support team and customers',
                'status': 'DONE',
                'priority': 'MEDIUM',
                'assignee_email': 'product@supafunnel.com',
                'due_date': timezone.now() - timedelta(days=30)
            },
            {
                'title': 'Portal Design',
                'description': 'Design user-friendly support portal interface',
                'status': 'IN_PROGRESS',
                'priority': 'HIGH',
                'assignee_email': 'designer@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=20)
            },
            {
                'title': 'Knowledge Base Setup',
                'description': 'Create and organize FAQ and help articles',
                'status': 'TODO',
                'priority': 'MEDIUM',
                'assignee_email': 'support@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=35)
            },
            {
                'title': 'Integration with CRM',
                'description': 'Integrate portal with existing customer relationship system',
                'status': 'TODO',
                'priority': 'HIGH',
                'assignee_email': 'developer@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=45)
            }
        ]

        for task_data in support_tasks:
            task, created = Task.objects.get_or_create(
                project=support_project,
                title=task_data['title'],
                defaults=task_data
            )
            if created:
                self.stdout.write(f'Created task: {task.title}')

        # Create tasks for Product Launch
        product_project = Project.objects.get(name='Product Launch - New Feature')
        product_tasks = [
            {
                'title': 'Feature Development',
                'description': 'Complete development of new product feature',
                'status': 'IN_PROGRESS',
                'priority': 'URGENT',
                'assignee_email': 'developer@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=10)
            },
            {
                'title': 'Documentation',
                'description': 'Create user documentation and release notes',
                'status': 'TODO',
                'priority': 'HIGH',
                'assignee_email': 'technical-writer@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=15)
            },
            {
                'title': 'Marketing Materials',
                'description': 'Prepare launch announcement and promotional materials',
                'status': 'TODO',
                'priority': 'MEDIUM',
                'assignee_email': 'marketing@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=20)
            },
            {
                'title': 'Beta Testing',
                'description': 'Conduct beta testing with select customers',
                'status': 'REVIEW',
                'priority': 'HIGH',
                'assignee_email': 'qa@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=5)
            }
        ]

        for task_data in product_tasks:
            task, created = Task.objects.get_or_create(
                project=product_project,
                title=task_data['title'],
                defaults=task_data
            )
            if created:
                self.stdout.write(f'Created task: {task.title}')

        # Create tasks for Security Audit
        security_project = Project.objects.get(name='Security Audit')
        security_tasks = [
            {
                'title': 'Vulnerability Assessment',
                'description': 'Perform comprehensive security vulnerability scan',
                'status': 'IN_PROGRESS',
                'priority': 'URGENT',
                'assignee_email': 'security@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=5)
            },
            {
                'title': 'Penetration Testing',
                'description': 'Conduct ethical hacking to identify security weaknesses',
                'status': 'TODO',
                'priority': 'HIGH',
                'assignee_email': 'security@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=10)
            },
            {
                'title': 'Security Policy Review',
                'description': 'Review and update security policies and procedures',
                'status': 'TODO',
                'priority': 'MEDIUM',
                'assignee_email': 'compliance@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=12)
            },
            {
                'title': 'Employee Training',
                'description': 'Conduct security awareness training for all staff',
                'status': 'TODO',
                'priority': 'LOW',
                'assignee_email': 'hr@supafunnel.com',
                'due_date': timezone.now() + timedelta(days=15)
            }
        ]

        for task_data in security_tasks:
            task, created = Task.objects.get_or_create(
                project=security_project,
                title=task_data['title'],
                defaults=task_data
            )
            if created:
                self.stdout.write(f'Created task: {task.title}')

        # Create some sample comments for demonstration
        design_task = Task.objects.get(title='Design Homepage Layout')
        comments_data = [
            {
                'content': 'Initial design approved by stakeholders. Ready for development handoff.',
                'author_email': 'manager@supafunnel.com'
            },
            {
                'content': 'Design system and component library completed. All assets are ready.',
                'author_email': 'designer@supafunnel.com'
            }
        ]

        for comment_data in comments_data:
            comment, created = TaskComment.objects.get_or_create(
                task=design_task,
                content=comment_data['content'],
                author_email=comment_data['author_email']
            )
            if created:
                self.stdout.write(f'Created comment by {comment.author_email}')

        self.stdout.write(
            self.style.SUCCESS('Sample data created successfully!')
        )
        self.stdout.write(f'Created {Project.objects.count()} projects')
        self.stdout.write(f'Created {Task.objects.count()} tasks')
        self.stdout.write(f'Created {TaskComment.objects.count()} comments')
