#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Создаёт организацию «СМУ 88» под ООО «Зелёный Вывоз» и историю вывозов за ~6 месяцев.

Запуск на сервере:
  DEMO_SEED_ALLOW_PRODUCTION=1 python scripts/seed_smu88.py

Локально:
  python scripts/seed_smu88.py

Параметры:
  Название: СМУ 88
  Компания: ООО «Зелёный Вывоз»
  Тип: Застройщик
  Логин: smy88@mail.ru
  Пароль: test123
  Контакт: Денис, +7 987 777 77 77

Заявки: завершённые, 1–10 тонн за раз, разные материалы, даты за последние 6 месяцев.
Повторный запуск не дублирует заявки, если у СМУ 88 уже есть завершённые.
"""
import os
import sys
from datetime import timedelta
from decimal import Decimal
import random

if __name__ == '__main__':
    _script_dir = os.path.dirname(os.path.abspath(__file__))
    _project_root = os.path.dirname(_script_dir)
    if _project_root not in sys.path:
        sys.path.insert(0, _project_root)
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vuvoz.settings')
    import django

    django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone

from collection.models import (
    CompanyProfile,
    CollectionRequest,
    InstitutionProfile,
    Material,
    PriceList,
    RequestMaterialLine,
)

User = get_user_model()

PASSWORD = 'test123'
EMAIL = 'smy88@mail.ru'
INST_NAME = 'СМУ 88'
INST_TYPE = 'Застройщик'
CONTACT = 'Денис'
PHONE = '+7 987 777 77 77'
COMPANY_NAME = 'ООО «Зелёный Вывоз»'
COMPANY_EMAIL = 'company1@test.com'

MATERIAL_CODES = [
    'archive', 'newspapers', 'canisters', 'cardboard', 'paper',
    'metal', 'polyethylene', 'mixed', 'glass',
]


def _get_password():
    if os.environ.get('DEMO_SEED_ALLOW_PRODUCTION') == '1':
        return os.environ.get('DEMO_SEED_PASSWORD', PASSWORD)
    try:
        from django.conf import settings

        if not settings.DEBUG:
            raise RuntimeError('production')
    except RuntimeError:
        raise RuntimeError(
            'На сервере задайте DEMO_SEED_ALLOW_PRODUCTION=1 (см. README_SETUP.md).'
        ) from None
    return os.environ.get('DEMO_SEED_PASSWORD', PASSWORD)


def _ensure_materials():
    today = timezone.now().date()
    defaults = {
        'archive': ('Архивная бумага', Decimal('12')),
        'newspapers': ('Газеты', Decimal('14')),
        'canisters': ('Канистры/флаконы', Decimal('18')),
        'cardboard': ('Картон', Decimal('11')),
        'paper': ('Макулатура', Decimal('15')),
        'metal': ('Металл бытовой', Decimal('20')),
        'polyethylene': ('Полиэтилен/стрейч пленка', Decimal('16')),
        'mixed': ('Смешанная макулатура', Decimal('10')),
        'glass': ('Стекло (бутылки)', Decimal('13')),
    }
    objs = {}
    for i, code in enumerate(MATERIAL_CODES):
        name, price = defaults[code]
        material, _ = Material.objects.update_or_create(
            code=code,
            defaults={'name': name, 'is_active': True, 'sort_order': i},
        )
        PriceList.objects.update_or_create(
            material=material,
            defaults={
                'price_per_kg': price,
                'is_active': True,
                'valid_from': today - timedelta(days=200),
            },
        )
        objs[code] = material
    return objs


def _find_company():
    company = CompanyProfile.objects.filter(company_name__icontains='Зелёный Вывоз').first()
    if company:
        return company
    company = CompanyProfile.objects.filter(user__email=COMPANY_EMAIL).first()
    if company:
        if company.company_name != COMPANY_NAME:
            company.company_name = COMPANY_NAME
            company.save(update_fields=['company_name'])
        return company

    # Локально / если демо-компании ещё нет — создаём ООО «Зелёный Вывоз»
    password = _get_password()
    user, created = User.objects.get_or_create(
        username=COMPANY_EMAIL,
        defaults={
            'email': COMPANY_EMAIL,
            'role': User.Role.COMPANY,
            'is_active': True,
        },
    )
    if created or not user.check_password(password):
        user.set_password(password)
        user.role = User.Role.COMPANY
        user.is_active = True
        user.save()
    company, _ = CompanyProfile.objects.update_or_create(
        user=user,
        defaults={
            'company_name': COMPANY_NAME,
            'address': 'г. Москва, ул. Экологическая, 10',
            'contact_phone': '+7 495 111-22-33',
            'contact_email': COMPANY_EMAIL,
        },
    )
    print(f'  Создана компания: {COMPANY_NAME} ({COMPANY_EMAIL} / {password})')
    return company


def _create_institution(company):
    password = _get_password()
    user, created = User.objects.get_or_create(
        username=EMAIL,
        defaults={
            'email': EMAIL,
            'role': User.Role.INSTITUTION,
            'is_active': True,
        },
    )
    user.email = EMAIL
    user.role = User.Role.INSTITUTION
    user.is_active = True
    user.set_password(password)
    user.save()

    inst, inst_created = InstitutionProfile.objects.update_or_create(
        user=user,
        defaults={
            'parent_company': company,
            'institution_name': INST_NAME,
            'address': 'г. Москва, строительная площадка СМУ 88',
            'contact_person': CONTACT,
            'phone': PHONE,
            'email': EMAIL,
            'institution_type': INST_TYPE,
            'contact_person_on_site': CONTACT,
            'phone_on_site': PHONE,
        },
    )
    print(
        f'{"Создана" if inst_created else "Обновлена"} организация: {INST_NAME} '
        f'-> {company.company_name} ({EMAIL} / {password})'
    )
    if created:
        print(f'  Пользователь создан: {EMAIL}')
    return inst


def _tons_to_kg(tons: float) -> Decimal:
    return (Decimal(str(tons)) * Decimal('1000')).quantize(Decimal('0.01'))


def _split_total_kg(total_kg: Decimal, codes: list[str]) -> list[tuple[str, Decimal]]:
    """Разбить общий вес на 2–4 материала."""
    n = len(codes)
    weights = [random.randint(15, 40) for _ in range(n)]
    s = sum(weights)
    parts = []
    remaining = total_kg
    for i, code in enumerate(codes):
        if i == n - 1:
            kg = remaining
        else:
            kg = (total_kg * Decimal(weights[i]) / Decimal(s)).quantize(Decimal('0.01'))
            remaining -= kg
        if kg > 0:
            parts.append((code, kg))
    return parts


def _create_completed(inst, company, material_objs, line_specs, created_at, comment):
    completed_at = created_at + timedelta(days=random.randint(2, 9))
    collection_date = completed_at.date()
    req = CollectionRequest(
        institution=inst,
        receiving_company=company,
        status=CollectionRequest.Status.COMPLETED,
        comment=comment,
        pickup_address=inst.address or 'г. Москва, строительная площадка СМУ 88',
        desired_date=created_at.date() + timedelta(days=2),
        estimated_collection_date=collection_date,
        actual_collection_date=collection_date,
        completed_at=completed_at,
    )
    req.save()
    for code, kg in line_specs:
        RequestMaterialLine.objects.create(
            collection_request=req,
            material=material_objs[code],
            amount_kg=kg,
        )
    req.save()
    req.actual_amount = req.paper_weight_kg
    req.actual_value = req.estimated_value
    req.save(update_fields=['actual_amount', 'actual_value'])
    CollectionRequest.objects.filter(pk=req.pk).update(created_at=created_at)
    return req


def _seed_history(inst, company, material_objs):
    existing = CollectionRequest.objects.filter(
        institution=inst,
        status=CollectionRequest.Status.COMPLETED,
    ).count()
    if existing > 0 and os.environ.get('DEMO_SEED_FORCE') != '1':
        print(
            f'У «{INST_NAME}» уже есть {existing} завершённых заявок. '
            'Пропуск истории. Для пересоздания: DEMO_SEED_FORCE=1 '
            '(сначала удалите старые заявки вручную).'
        )
        return 0

    random.seed(88)
    now = timezone.now()
    # ~12–14 вывозов за 6 месяцев
    count = 14
    created = 0
    for i in range(count):
        days_ago = int(180 * (i + 1) / (count + 1)) + random.randint(-3, 3)
        days_ago = max(5, min(175, days_ago))
        created_at = now - timedelta(days=days_ago)

        tons = round(random.uniform(1.0, 10.0), 1)
        total_kg = _tons_to_kg(tons)
        n_materials = random.randint(2, 4)
        codes = random.sample(MATERIAL_CODES, n_materials)
        line_specs = _split_total_kg(total_kg, codes)

        _create_completed(
            inst,
            company,
            material_objs,
            line_specs,
            created_at,
            f'Вывоз строительного вторсырья СМУ 88 (~{tons} т)',
        )
        created += 1
        print(f'  Заявка #{created}: ~{tons} т, {n_materials} материалов, {created_at.date()}')

    # Одна текущая (новая) заявка ~3 тонны
    active_codes = random.sample(MATERIAL_CODES, 3)
    active_specs = _split_total_kg(_tons_to_kg(3.2), active_codes)
    req = CollectionRequest(
        institution=inst,
        receiving_company=company,
        status=CollectionRequest.Status.NEW,
        comment='Текущая заявка СМУ 88 на вывоз (~3.2 т)',
        pickup_address=inst.address or 'г. Москва, строительная площадка СМУ 88',
        desired_date=timezone.localdate() + timedelta(days=5),
    )
    req.save()
    for code, kg in active_specs:
        RequestMaterialLine.objects.create(
            collection_request=req,
            material=material_objs[code],
            amount_kg=kg,
        )
    req.save()
    print('  + 1 новая заявка (~3.2 т)')
    return created


def run():
    print('Материалы и цены...')
    material_objs = _ensure_materials()

    print('Компания...')
    company = _find_company()
    print(f'  {company.company_name}')

    print('Организация СМУ 88...')
    inst = _create_institution(company)

    print('История вывозов за ~6 месяцев...')
    n = _seed_history(inst, company, material_objs)

    print()
    print('=' * 60)
    print(f'Готово: {INST_NAME} ({INST_TYPE})')
    print(f'  Компания: {company.company_name}')
    print(f'  Логин: {EMAIL}')
    print(f'  Пароль: {_get_password()}')
    print(f'  Контакт: {CONTACT}, {PHONE}')
    print(f'  Завершённых заявок создано в этом запуске: {n}')
    print('=' * 60)


if __name__ == '__main__':
    run()
