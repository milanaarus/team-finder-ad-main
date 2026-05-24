def normalize_skill_name(name):
    """Нормализует имя навыка: убирает лишние пробелы."""
    return " ".join(str(name).strip().split())
