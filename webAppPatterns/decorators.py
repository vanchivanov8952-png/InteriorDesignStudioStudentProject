from functools import wraps
from django.utils import timezone
from django.core.mail import send_mail


class BehaviorDecorator:
    """Базовый декоратор для добавления поведения объектам"""

    def __init__(self, obj):
        self.obj = obj

    def __getattr__(self, name):
        return getattr(self.obj, name)


class NotifiableBehavior(BehaviorDecorator):
    """Декоратор для добавления уведомлений"""

    def notify(self, message):
        """Отправка уведомления"""
        if hasattr(self.obj, 'email'):
            send_mail(
                'Уведомление от дизайн-студии',
                message,
                'noreply@designstudio.com',
                [self.obj.email],
                fail_silently=True,
            )
        return self


class LoggableBehavior(BehaviorDecorator):
    """Декоратор для добавления логирования"""

    def log_action(self, action, user=None):
        """Логирование действий"""
        log_entry = {
            'object_type': self.obj.__class__.__name__,
            'object_id': self.obj.id,
            'action': action,
            'timestamp': timezone.now(),
            'user': user.email if user else 'system'
        }
        # Здесь можно сохранять лог в БД или файл
        print(f"LOG: {log_entry}")
        return self


class StatusChangeBehavior(BehaviorDecorator):
    """Декоратор для управления статусами"""

    def change_status(self, new_status):
        """Изменение статуса с проверкой"""
        if hasattr(self.obj, 'status'):
            old_status = self.obj.status
            self.obj.status = new_status
            self.obj.save()

            # Логирование изменения статуса
            if hasattr(self.obj, 'log_action'):
                self.obj.log_action(f"Статус изменен с {old_status} на {new_status}")

            # Уведомление об изменении статуса
            if hasattr(self.obj, 'notify'):
                self.obj.notify(f"Статус изменен на {new_status}")
        return self


class VersionControlBehavior(BehaviorDecorator):
    """Декоратор для версионирования объектов"""

    def __init__(self, obj):
        super().__init__(obj)
        self._versions = []

    def save_version(self):
        """Сохранение версии объекта"""
        import json
        version_data = {
            'timestamp': timezone.now(),
            'data': self.obj.__dict__.copy()
        }
        self._versions.append(version_data)
        return self

    def get_history(self):
        """Получение истории изменений"""
        return self._versions


class WorkflowBehavior(BehaviorDecorator):
    """Декоратор для workflow процессов"""

    def process_through_stages(self, stages):
        """Проход через этапы workflow"""
        for stage in stages:
            if hasattr(self.obj, 'change_status'):
                self.obj.change_status(stage)
            # Дополнительная логика для каждого этапа
            yield stage
        return self