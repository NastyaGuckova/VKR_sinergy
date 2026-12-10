import pandas as pd
from .models import Storage


def import_storage_from_excel(file, added_by=None, department=None):
    

    df = pd.read_excel(file)
    messages = []
    created_count = 0
    updated_count = 0
    skipped_count = 0

    for index, row in df.iterrows():
        name = row.get("name")
        sap = row.get("sap")
        quantity = row.get("quantity", 0)
        unit = row.get("unit", "шт")
        category = row.get("category", "")
        incoming = row.get("incoming", None)
        outgoing = row.get("outgoing", None)
        comment = row.get("comment", "")

        if not name:
            messages.append(f"Строка {index + 2}: пропущена — 'name' пустое.")
            skipped_count += 1
            continue
        if pd.isna(sap):
            messages.append(f"Строка {index + 2}: пропущена — 'sap' пустой.")
            skipped_count += 1
            continue

        try:
            sap = int(sap)
            quantity = int(quantity)
        except (ValueError, TypeError):
            messages.append(f"Строка {index + 2}: пропущена — 'sap' или 'quantity' не число.")
            skipped_count += 1
            continue

        try:
            obj = Storage.objects.get(sap=sap)
            obj.quantity += quantity
            obj.save()
            messages.append(f"Строка {index + 2}: обновлено количество для SAP {sap}.")
            updated_count += 1
        except Storage.DoesNotExist:
            Storage.objects.create(
                name=name,
                sap=sap,
                quantity=quantity,
                unit=unit,
                category=category,
                added_by=added_by,
                department=department,
                incoming=incoming,
                outgoing=outgoing,
                comment=comment,
            )
            messages.append(f"Строка {index + 2}: создан новый материал с SAP {sap}.")
            created_count += 1

    summary = f"Импорт завершён: создано — {created_count}, обновлено — {updated_count}, пропущено — {skipped_count}."
    return messages, summary
