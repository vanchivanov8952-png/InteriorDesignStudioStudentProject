from abc import ABC, abstractmethod
from django.contrib.contenttypes.models import ContentType
from django.db import transaction


class AbstractObjectFactory(ABC):
    """Абстрактная фабрика для создания объектов системы"""

    @abstractmethod
    def create_client(self, **kwargs):
        pass

    @abstractmethod
    def create_project(self, **kwargs):
        pass

    @abstractmethod
    def create_task(self, **kwargs):
        pass

    @abstractmethod
    def create_contract(self, **kwargs):
        pass

    @abstractmethod
    def create_payment(self, **kwargs):
        pass


class DesignStudioFactory(AbstractObjectFactory):
    """Конкретная фабрика для создания объектов дизайн-студии"""

    def create_client(self, **kwargs):
        from .models import Client
        return Client.objects.create(**kwargs)

    def create_project(self, **kwargs):
        from .models import Project
        return Project.objects.create(**kwargs)

    def create_task(self, **kwargs):
        from .models import Task
        return Task.objects.create(**kwargs)

    def create_contract(self, **kwargs):
        from .models import Contract
        return Contract.objects.create(**kwargs)

    def create_payment(self, **kwargs):
        from .models import Payment
        return Payment.objects.create(**kwargs)


class ProjectFactory(AbstractObjectFactory):
    """Фабрика для создания объектов конкретного проекта"""

    def __init__(self, project):
        self.project = project

    def create_client(self, **kwargs):
        from .models import Client
        return Client.objects.create(**kwargs)

    def create_project(self, **kwargs):
        from .models import Project
        return self.project

    def create_task(self, **kwargs):
        from .models import Task
        return Task.objects.create(project=self.project, **kwargs)

    def create_contract(self, **kwargs):
        from .models import Contract
        return Contract.objects.create(project=self.project, **kwargs)

    def create_payment(self, **kwargs):
        from .models import Payment
        return Payment.objects.create(project=self.project, **kwargs)