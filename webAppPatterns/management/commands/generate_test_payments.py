from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from webAppPatterns.models import Payment, Project, Contract, Client, Designer
import random


class Command(BaseCommand):
    help = 'Generate test payment data for trend analysis'

    def handle(self, *args, **options):
        # Создаем тестового клиента
        client, created = Client.objects.get_or_create(
            email='test@example.com',
            defaults={
                'full_name': 'Тестовый Клиент',
                'phone': '+7 (999) 123-45-67',
                'status': 'active'
            }
        )

        # Создаем дизайнера
        designer, created = Designer.objects.get_or_create(
            email='designer@example.com',
            defaults={
                'full_name': 'Тестовый Дизайнер',
                'phone': '+7 (999) 765-43-21',
                'role': 'designer',
                'status': 'active'
            }
        )

        # Создаем проект
        project, created = Project.objects.get_or_create(
            title='Тестовый проект для анализа',
            defaults={
                'client': client,
                'designer': designer,
                'status': 'completed',
                'budget': '1000000'
            }
        )

        # Создаем договор
        contract, created = Contract.objects.get_or_create(
            project=project,
            defaults={
                'contract_number': f'CONT-{timezone.now().year}-001',
                'status': 'signed',
                'file_url': 'http://example.com/contract.pdf'
            }
        )

        # Очищаем старые платежи
        Payment.objects.filter(project=project).delete()

        # Генерируем платежи с трендом роста
        start_date = timezone.now() - timedelta(days=180)
        base_amount = Decimal('10000')

        created_count = 0
        for i in range(20):  # 20 платежей
            # Создаем тренд роста
            growth_factor = 1 + (i * 0.1)  # Рост на 10% с каждым платежом
            amount = base_amount * Decimal(str(growth_factor))

            # Добавляем случайную вариацию
            variation = Decimal(str(random.uniform(0.8, 1.2)))
            amount = amount * variation

            # Дата платежа с прогрессией
            payment_date = start_date + timedelta(days=i * 9)

            payment = Payment.objects.create(
                project=project,
                contract=contract,
                amount=amount,
                payment_method=random.choice(['card', 'bank_transfer', 'online']),
                status='paid',  # Важно: статус 'paid'
                paid_at=payment_date
            )
            created_count += 1
            self.stdout.write(f"Created payment {created_count}: {amount} rub on {payment_date.date()}")

        self.stdout.write(self.style.SUCCESS(f'Successfully generated {created_count} test payments'))