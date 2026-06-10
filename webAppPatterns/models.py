from datetime import datetime
from decimal import Decimal

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


# ============================================
# Модели пользователей и клиентов
# ============================================

class Client(models.Model):
    """Клиент студии"""
    STATUS_CHOICES = [
        ('active', 'Активный'),
        ('inactive', 'Неактивный'),
        ('lead', 'Потенциальный'),
    ]

    full_name = models.CharField(max_length=255, verbose_name='ФИО клиента')
    email = models.EmailField(verbose_name='электронная почта')
    phone = models.CharField(max_length=20, verbose_name='телефон')
    registration_date = models.DateTimeField(auto_now_add=True, verbose_name='дата регистрации')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='lead', verbose_name='статус клиента')

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ['-registration_date']

    def __str__(self):
        return f"{self.full_name} ({self.email})"


class Designer(models.Model):
    """Дизайнер / сотрудник"""
    ROLE_CHOICES = [
        ('designer', 'Дизайнер'),
        ('senior_designer', 'Ведущий дизайнер'),
        ('art_director', 'Арт-директор'),
        ('manager', 'Менеджер'),
    ]

    STATUS_CHOICES = [
        ('active', 'Активный'),
        ('inactive', 'Неактивный'),
        ('on_leave', 'В отпуске'),
    ]

    full_name = models.CharField(max_length=255, verbose_name='ФИО дизайнера')
    email = models.EmailField(verbose_name='электронная почта')
    phone = models.CharField(max_length=20, verbose_name='телефон')
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='designer', verbose_name='роль сотрудника')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='active', verbose_name='статус дизайнера')

    class Meta:
        verbose_name = 'Дизайнер'
        verbose_name_plural = 'Дизайнеры'

    def __str__(self):
        return f"{self.full_name} ({self.get_role_display()})"


# ============================================
# Заявки и брифы
# ============================================

class Application(models.Model):
    """Первичная заявка клиента"""
    PROPERTY_CHOICES = [
        ('apartment', 'Квартира'),
        ('house', 'Дом'),
        ('office', 'Офис'),
        ('commercial', 'Коммерческая недвижимость'),
    ]

    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('in_review', 'На рассмотрении'),
        ('approved', 'Одобрена'),
        ('rejected', 'Отклонена'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='applications',
                               verbose_name='ссылка на клиента')
    type_of_property = models.CharField(max_length=50, choices=PROPERTY_CHOICES, verbose_name='тип объекта')
    area = models.IntegerField(validators=[MinValueValidator(1)], verbose_name='площадь')
    budget = models.CharField(max_length=100, blank=True, null=True, verbose_name='предварительный бюджет')
    description = models.TextField(blank=True, verbose_name='описание заявки')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='new', verbose_name='статус заявки')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='дата создания')

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']

    def __str__(self):
        return f"Заявка #{self.id} - {self.client.full_name}"


class Brief(models.Model):
    """Подробные пожелания клиента"""
    ROOM_TYPE_CHOICES = [
        ('living', 'Гостиная'),
        ('bedroom', 'Спальня'),
        ('kitchen', 'Кухня'),
        ('bathroom', 'Ванная'),
        ('office', 'Кабинет'),
        ('whole', 'Все помещение'),
    ]

    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='brief',
                                       verbose_name='ссылка на заявку')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='briefs',
                               verbose_name='ссылка на клиента')
    area = models.IntegerField(validators=[MinValueValidator(1)], verbose_name='площадь')
    room_type = models.CharField(max_length=50, choices=ROOM_TYPE_CHOICES, verbose_name='тип помещения')
    styles = models.TextField(verbose_name='предпочитаемые стили')
    colors = models.TextField(verbose_name='предпочитаемые цвета')
    functionality = models.TextField(verbose_name='функциональные требования')
    budget = models.CharField(max_length=100, verbose_name='бюджет клиента')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='дата создания')

    class Meta:
        verbose_name = 'Бриф'
        verbose_name_plural = 'Брифы'

    def __str__(self):
        return f"Бриф к заявке #{self.application.id}"


# ============================================
# Основные модели проекта (ПРАВИЛЬНЫЕ Django модели)
# ============================================

class DesignProject(models.Model):
    """Модель дизайн-проекта (ОСНОВНАЯ)"""

    # Статусы проекта
    STATUS_CHOICES = [
        ('DRAFT', 'Черновик'),
        ('BRIEFING', 'Сбор требований'),
        ('CONCEPT_READY', 'Концепция готова'),
        ('LAYOUT_READY', 'Планировка готова'),
        ('IN_PROGRESS', 'В работе'),
        ('READY_FOR_FURTHER', 'Готов к дальнейшей работе'),
        ('COMPLETED', 'Завершен'),
        ('CANCELLED', 'Отменен'),
    ]

    # Статусы оплаты
    PAYMENT_STATUS_CHOICES = [
        ('NOT_PAID', 'Не оплачен'),
        ('AWAITING', 'Ожидает оплаты'),
        ('PAID', 'Оплачен'),
        ('CONFIRMED', 'Подтвержден'),
        ('OVERDUE', 'Просрочен'),
    ]

    # Основные поля
    title = models.CharField(max_length=255, verbose_name='название проекта')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='design_projects', null=True, blank=True)
    designer = models.ForeignKey(Designer, on_delete=models.SET_NULL, null=True, blank=True, related_name='design_projects')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='DRAFT')
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # JSON поля для хранения данных этапов
    brief_data = models.JSONField(default=dict, blank=True)
    concept_data = models.JSONField(default=dict, blank=True)
    layout_data = models.JSONField(default=dict, blank=True)
    payment_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_status = models.CharField(max_length=50, choices=PAYMENT_STATUS_CHOICES, default='NOT_PAID')

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'design_projects'
        ordering = ['-created_at']
        verbose_name = 'Дизайн-проект'
        verbose_name_plural = 'Дизайн-проекты'


class Project(models.Model):
    """Дизайн-проект (альтернативная модель для совместимости)"""
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('in_progress', 'В работе'),
        ('review', 'На проверке'),
        ('completed', 'Завершен'),
        ('cancelled', 'Отменен'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='projects',
                               verbose_name='ссылка на клиента')
    designer = models.ForeignKey(Designer, on_delete=models.SET_NULL, null=True, related_name='projects',
                                 verbose_name='ссылка на дизайнера')
    application = models.OneToOneField(Application, on_delete=models.SET_NULL, null=True, related_name='project',
                                       verbose_name='ссылка на заявку')
    brief = models.OneToOneField(Brief, on_delete=models.SET_NULL, null=True, related_name='project',
                                 verbose_name='ссылка на бриф')
    title = models.CharField(max_length=255, verbose_name='название проекта')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft', verbose_name='статус проекта')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='дата создания')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='дата завершения')
    budget = models.CharField(max_length=100, blank=True, null=True, verbose_name='бюджет проекта')

    class Meta:
        verbose_name = 'Проект'
        verbose_name_plural = 'Проекты'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} (клиент: {self.client.full_name})"


# ============================================
# Связанные модели
# ============================================

class Room(models.Model):
    """Помещение внутри проекта"""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='rooms',
                                verbose_name='ссылка на проект')
    name = models.CharField(max_length=255, verbose_name='название помещения')
    area = models.IntegerField(validators=[MinValueValidator(1)], verbose_name='площадь помещения')
    parameters = models.TextField(blank=True, verbose_name='параметры помещения')

    class Meta:
        verbose_name = 'Помещение'
        verbose_name_plural = 'Помещения'

    def __str__(self):
        return f"{self.name} (проект: {self.project.title})"


class Moodboard(models.Model):
    """Визуальная концепция / подборка"""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='moodboards',
                                verbose_name='ссылка на проект')
    title = models.CharField(max_length=255, verbose_name='название')
    description = models.TextField(blank=True, verbose_name='описание')
    image_url = models.URLField(max_length=500, verbose_name='ссылка на изображение')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='дата создания')

    class Meta:
        verbose_name = 'Moodboard'
        verbose_name_plural = 'Moodboards'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.project.title}"


class AIGeneration(models.Model):
    """Результаты AI-генерации"""
    GENERATION_TYPES = [
        ('concept', 'Концепция'),
        ('layout', 'Планировка'),
        ('color', 'Цветовое решение'),
        ('furniture', 'Меблировка'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='ai_generations',
                                verbose_name='ссылка на проект')
    generation_type = models.CharField(max_length=50, choices=GENERATION_TYPES, verbose_name='тип генерации')
    input_data = models.TextField(verbose_name='входные данные')
    result = models.TextField(verbose_name='результат генерации')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='дата создания')

    class Meta:
        verbose_name = 'AI-генерация'
        verbose_name_plural = 'AI-генерации'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_generation_type_display()} для {self.project.title}"


class File(models.Model):
    """Файлы проекта"""
    FILE_TYPES = [
        ('image', 'Изображение'),
        ('document', 'Документ'),
        ('contract', 'Договор'),
        ('drawing', 'Чертеж'),
        ('presentation', 'Презентация'),
        ('invoice', 'Счет'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='files',
                                verbose_name='ссылка на проект')
    uploaded_by = models.ForeignKey(Designer, on_delete=models.SET_NULL, null=True, related_name='uploaded_files',
                                    verbose_name='кто загрузил файл')
    file_name = models.CharField(max_length=255, verbose_name='имя файла')
    file_type = models.CharField(max_length=50, choices=FILE_TYPES, verbose_name='тип файла')
    url = models.URLField(max_length=500, verbose_name='ссылка на файл')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='дата загрузки')

    class Meta:
        verbose_name = 'Файл'
        verbose_name_plural = 'Файлы'
        ordering = ['-created_at']

    def __str__(self):
        return self.file_name


class Task(models.Model):
    """Задачи по проектам"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('in_progress', 'В работе'),
        ('completed', 'Выполнена'),
        ('overdue', 'Просрочена'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks',
                                verbose_name='ссылка на проект')
    assigned_to = models.ForeignKey(Designer, on_delete=models.SET_NULL, null=True, related_name='tasks',
                                    verbose_name='назначенный дизайнер')
    title = models.CharField(max_length=255, verbose_name='название задачи')
    description = models.TextField(blank=True, verbose_name='описание')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending', verbose_name='статус задачи')
    deadline = models.DateTimeField(verbose_name='срок выполнения')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='дата создания')

    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'
        ordering = ['deadline']

    def __str__(self):
        return f"{self.title} - {self.project.title}"


class Message(models.Model):
    """Сообщения по проекту"""
    SENDER_TYPES = [
        ('client', 'Клиент'),
        ('designer', 'Дизайнер'),
        ('system', 'Система'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='messages',
                                verbose_name='ссылка на проект')
    sender_id = models.IntegerField(verbose_name='идентификатор отправителя')
    sender_type = models.CharField(max_length=20, choices=SENDER_TYPES, verbose_name='тип отправителя')
    text = models.TextField(verbose_name='текст сообщения')
    attachment_url = models.URLField(max_length=500, blank=True, null=True, verbose_name='ссылка на вложение')
    sent_at = models.DateTimeField(auto_now_add=True, verbose_name='дата и время отправки')

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['sent_at']

    def __str__(self):
        return f"Сообщение в {self.project.title} от {self.sender_type}"


class Contract(models.Model):
    """Договоры по проектам"""
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('sent', 'Отправлен'),
        ('signed', 'Подписан'),
        ('cancelled', 'Аннулирован'),
    ]

    project = models.OneToOneField(Project, on_delete=models.CASCADE, related_name='contract',
                                   verbose_name='ссылка на проект')
    design_project = models.ForeignKey(DesignProject, on_delete=models.SET_NULL, null=True, blank=True, related_name='contracts')
    contract_number = models.CharField(max_length=100, unique=True, verbose_name='номер договора')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft', verbose_name='статус договора')
    file_url = models.URLField(max_length=500, blank=True, null=True, verbose_name='ссылка на файл договора')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='дата создания')
    signed_at = models.DateTimeField(null=True, blank=True, verbose_name='дата подписания')

    class Meta:
        verbose_name = 'Договор'
        verbose_name_plural = 'Договоры'

    def __str__(self):
        return f"{self.contract_number} - {self.project.title}"


class Payment(models.Model):
    """Оплаты по проектам и договорам"""
    PAYMENT_METHODS = [
        ('cash', 'Наличные'),
        ('card', 'Банковская карта'),
        ('bank_transfer', 'Банковский перевод'),
        ('online', 'Онлайн-платеж'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('paid', 'Оплачен'),
        ('failed', 'Ошибка'),
        ('refunded', 'Возвращен'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='payments',
                                verbose_name='ссылка на проект')
    design_project = models.ForeignKey(DesignProject, on_delete=models.CASCADE, null=True, blank=True, related_name='payments')
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='payments',
                                 verbose_name='ссылка на договор')
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))],
                                 verbose_name='сумма оплаты')
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHODS, verbose_name='способ оплаты')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending', verbose_name='статус оплаты')
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name='дата оплаты')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='дата создания записи')

    class Meta:
        verbose_name = 'Оплата'
        verbose_name_plural = 'Оплаты'
        ordering = ['-created_at']

    def __str__(self):
        return f"Оплата {self.amount} по договору {self.contract.contract_number}"


class WorkflowTask(models.Model):
    """Модель для хранения задач workflow"""

    TASK_STATUS_CHOICES = [
        ('PENDING', 'Ожидает'),
        ('IN_PROGRESS', 'В процессе'),
        ('COMPLETED', 'Выполнена'),
        ('APPROVED', 'Согласована'),
        ('REJECTED', 'Отклонена'),
        ('PAID', 'Оплачена'),
        ('CONFIRMED', 'Подтверждена'),
    ]

    # ИСПРАВЛЕНО: используем DesignProject (Django модель), а не dataclass
    project = models.ForeignKey(DesignProject, on_delete=models.CASCADE, related_name='workflow_tasks')
    name = models.CharField(max_length=255)
    description = models.TextField()
    status = models.CharField(max_length=50, choices=TASK_STATUS_CHOICES, default='PENDING')
    assigned_to = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    result_data = models.JSONField(default=dict, blank=True)
    step_order = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.name} - {self.project.title}"

    class Meta:
        db_table = 'workflow_tasks'
        ordering = ['step_order', 'created_at']