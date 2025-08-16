import graphene
from graphene_django import DjangoObjectType
from django.db.models import Q
from .models import Organization, Project, Task, TaskComment


class OrganizationType(DjangoObjectType):
    class Meta:
        model = Organization
        fields = '__all__'


class ProjectType(DjangoObjectType):
    task_count = graphene.Int()
    completed_tasks_count = graphene.Int()
    completion_rate = graphene.Float()

    class Meta:
        model = Project
        fields = '__all__'

    def resolve_task_count(self, info):
        return self.tasks.count()

    def resolve_completed_tasks_count(self, info):
        return self.tasks.filter(status='DONE').count()

    def resolve_completion_rate(self, info):
        task_count = self.tasks.count()
        if task_count == 0:
            return 0
        completed_count = self.tasks.filter(status='DONE').count()
        return round((completed_count / task_count) * 100, 1)


class TaskType(DjangoObjectType):
    class Meta:
        model = Task
        fields = '__all__'


class TaskCommentType(DjangoObjectType):
    class Meta:
        model = TaskComment
        fields = '__all__'


class CreateOrganizationInput(graphene.InputObjectType):
    name = graphene.String(required=True)
    contact_email = graphene.String(required=True)


class CreateProjectInput(graphene.InputObjectType):
    organizationSlug = graphene.String(required=True)
    name = graphene.String(required=True)
    description = graphene.String()
    status = graphene.String()
    dueDate = graphene.Date()


class UpdateProjectInput(graphene.InputObjectType):
    id = graphene.ID(required=True)
    name = graphene.String()
    description = graphene.String()
    status = graphene.String()
    dueDate = graphene.Date()


class CreateTaskInput(graphene.InputObjectType):
    projectId = graphene.ID(required=True)
    title = graphene.String(required=True)
    description = graphene.String()
    status = graphene.String()
    priority = graphene.String()
    assigneeEmail = graphene.String()
    dueDate = graphene.DateTime()


class UpdateTaskInput(graphene.InputObjectType):
    id = graphene.ID(required=True)
    title = graphene.String()
    description = graphene.String()
    status = graphene.String()
    priority = graphene.String()
    assigneeEmail = graphene.String()
    dueDate = graphene.DateTime()


class CreateTaskCommentInput(graphene.InputObjectType):
    taskId = graphene.ID(required=True)
    content = graphene.String(required=True)
    authorEmail = graphene.String(required=True)


class Query(graphene.ObjectType):
    # Organization queries
    organizations = graphene.List(OrganizationType)
    organization = graphene.Field(OrganizationType, slug=graphene.String(required=True))
    
    # Project queries
    projects = graphene.List(ProjectType, organization_slug=graphene.String())
    project = graphene.Field(ProjectType, id=graphene.ID(required=True))
    
    # Task queries
    tasks = graphene.List(TaskType, project_id=graphene.ID(), organization_slug=graphene.String())
    task = graphene.Field(TaskType, id=graphene.ID(required=True))
    
    # Task comment queries
    task_comments = graphene.List(TaskCommentType, task_id=graphene.ID(required=True))
    
    # Statistics queries
    organization_stats = graphene.Field(
        graphene.JSONString,
        organization_slug=graphene.String(required=True)
    )

    def resolve_organizations(self, info):
        return Organization.objects.all()

    def resolve_organization(self, info, slug):
        return Organization.objects.filter(slug=slug).first()

    def resolve_projects(self, info, organization_slug=None):
        if organization_slug:
            return Project.objects.filter(organization__slug=organization_slug)
        return Project.objects.all()

    def resolve_project(self, info, id):
        return Project.objects.filter(id=id).first()

    def resolve_tasks(self, info, project_id=None, organization_slug=None):
        if project_id:
            return Task.objects.filter(project_id=project_id)
        elif organization_slug:
            return Task.objects.filter(project__organization__slug=organization_slug)
        return Task.objects.all()

    def resolve_task(self, info, id):
        return Task.objects.filter(id=id).first()

    def resolve_task_comments(self, info, task_id):
        return TaskComment.objects.filter(task_id=task_id)

    def resolve_organization_stats(self, info, organization_slug):
        try:
            org = Organization.objects.get(slug=organization_slug)
            projects = org.projects.all()
            
            total_projects = projects.count()
            active_projects = projects.filter(status='ACTIVE').count()
            completed_projects = projects.filter(status='COMPLETED').count()
            
            total_tasks = sum(project.task_count for project in projects)
            completed_tasks = sum(project.completed_tasks_count for project in projects)
            
            avg_completion_rate = 0
            if total_projects > 0:
                avg_completion_rate = sum(project.completion_rate for project in projects) / total_projects
            
            return {
                'totalProjects': total_projects,
                'activeProjects': active_projects,
                'completedProjects': completed_projects,
                'totalTasks': total_tasks,
                'completedTasks': completed_tasks,
                'avgCompletionRate': round(avg_completion_rate, 1)
            }
        except Organization.DoesNotExist:
            return None


class CreateOrganization(graphene.Mutation):
    class Arguments:
        input = CreateOrganizationInput(required=True)

    organization = graphene.Field(OrganizationType)
    success = graphene.Boolean()
    errors = graphene.List(graphene.String)

    def mutate(self, info, input):
        try:
            organization = Organization.objects.create(
                name=input.name,
                contact_email=input.contact_email
            )
            return CreateOrganization(
                organization=organization,
                success=True,
                errors=[]
            )
        except Exception as e:
            return CreateOrganization(
                organization=None,
                success=False,
                errors=[str(e)]
            )


class CreateProject(graphene.Mutation):
    class Arguments:
        input = CreateProjectInput(required=True)

    project = graphene.Field(ProjectType)
    success = graphene.Boolean()
    errors = graphene.List(graphene.String)

    def mutate(self, info, input):
        try:
            organization = Organization.objects.get(slug=input.organizationSlug)
            project = Project.objects.create(
                organization=organization,
                name=input.name,
                description=input.description or '',
                status=input.status or 'ACTIVE',
                due_date=input.dueDate
            )
            return CreateProject(
                project=project,
                success=True,
                errors=[]
            )
        except Organization.DoesNotExist:
            return CreateProject(
                project=None,
                success=False,
                errors=['Organization not found']
            )
        except Exception as e:
            return CreateProject(
                project=None,
                success=False,
                errors=[str(e)]
            )


class UpdateProject(graphene.Mutation):
    class Arguments:
        input = UpdateProjectInput(required=True)

    project = graphene.Field(ProjectType)
    success = graphene.Boolean()
    errors = graphene.List(graphene.String)

    def mutate(self, info, input):
        try:
            project = Project.objects.get(id=input.id)
            
            if input.name is not None:
                project.name = input.name
            if input.description is not None:
                project.description = input.description
            if input.status is not None:
                project.status = input.status
            if input.dueDate is not None:
                project.due_date = input.dueDate
                
            project.save()
            
            return UpdateProject(
                project=project,
                success=True,
                errors=[]
            )
        except Project.DoesNotExist:
            return UpdateProject(
                project=None,
                success=False,
                errors=['Project not found']
            )
        except Exception as e:
            return UpdateProject(
                project=None,
                success=False,
                errors=[str(e)]
            )


class CreateTask(graphene.Mutation):
    class Arguments:
        input = CreateTaskInput(required=True)

    task = graphene.Field(TaskType)
    success = graphene.Boolean()
    errors = graphene.List(graphene.String)

    def mutate(self, info, input):
        try:
            project = Project.objects.get(id=input.projectId)
            task = Task.objects.create(
                project=project,
                title=input.title,
                description=input.description or '',
                status=input.status or 'TODO',
                priority=input.priority or 'MEDIUM',
                assignee_email=input.assigneeEmail or '',
                due_date=input.dueDate
            )
            return CreateTask(
                task=task,
                success=True,
                errors=[]
            )
        except Project.DoesNotExist:
            return CreateTask(
                task=None,
                success=False,
                errors=['Project not found']
            )
        except Exception as e:
            return CreateTask(
                task=None,
                success=False,
                errors=[str(e)]
            )


class UpdateTask(graphene.Mutation):
    class Arguments:
        input = UpdateTaskInput(required=True)

    task = graphene.Field(TaskType)
    success = graphene.Boolean()
    errors = graphene.List(graphene.String)

    def mutate(self, info, input):
        try:
            task = Task.objects.get(id=input.id)
            
            if input.title is not None:
                task.title = input.title
            if input.description is not None:
                task.description = input.description
            if input.status is not None:
                task.status = input.status
            if input.priority is not None:
                task.priority = input.priority
            if input.assigneeEmail is not None:
                task.assignee_email = input.assigneeEmail
            if input.dueDate is not None:
                task.due_date = input.dueDate
                
            task.save()
            
            return UpdateTask(
                task=task,
                success=True,
                errors=[]
            )
        except Task.DoesNotExist:
            return UpdateTask(
                task=None,
                success=False,
                errors=['Task not found']
            )
        except Exception as e:
            return UpdateTask(
                task=None,
                success=False,
                errors=[str(e)]
            )


class CreateTaskComment(graphene.Mutation):
    class Arguments:
        input = CreateTaskCommentInput(required=True)

    comment = graphene.Field(TaskCommentType)
    success = graphene.Boolean()
    errors = graphene.List(graphene.String)

    def mutate(self, info, input):
        try:
            task = Task.objects.get(id=input.taskId)
            comment = TaskComment.objects.create(
                task=task,
                content=input.content,
                author_email=input.authorEmail
            )
            return CreateTaskComment(
                comment=comment,
                success=True,
                errors=[]
            )
        except Task.DoesNotExist:
            return CreateTaskComment(
                comment=None,
                success=False,
                errors=['Task not found']
            )
        except Exception as e:
            return CreateTaskComment(
                comment=None,
                success=False,
                errors=[str(e)]
            )


class DeleteProject(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    errors = graphene.List(graphene.String)

    def mutate(self, info, id):
        try:
            project = Project.objects.get(id=id)
            project.delete()
            return DeleteProject(
                success=True,
                errors=[]
            )
        except Project.DoesNotExist:
            return DeleteProject(
                success=False,
                errors=['Project not found']
            )
        except Exception as e:
            return DeleteProject(
                success=False,
                errors=[str(e)]
            )


class DeleteTask(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    errors = graphene.List(graphene.String)

    def mutate(self, info, id):
        try:
            task = Task.objects.get(id=id)
            task.delete()
            return DeleteTask(
                success=True,
                errors=[]
            )
        except Task.DoesNotExist:
            return DeleteTask(
                success=False,
                errors=['Task not found']
            )
        except Exception as e:
            return DeleteTask(
                success=False,
                errors=[str(e)]
            )


class Mutation(graphene.ObjectType):
    create_organization = CreateOrganization.Field()
    create_project = CreateProject.Field()
    update_project = UpdateProject.Field()
    delete_project = DeleteProject.Field()
    create_task = CreateTask.Field()
    update_task = UpdateTask.Field()
    delete_task = DeleteTask.Field()
    create_task_comment = CreateTaskComment.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)
