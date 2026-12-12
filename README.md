# cub3d-python

![Результат](docs/screenshot.png)

## Описание
Учебная реализация на Python: DDA, текстуры, движение и столкновения.

## Установка и запуск
```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python main.py maps/maze.cub
python main.py maps/maze.cub --no-window --out result.png
```

## Производительность
0.0128 с на кадр (около 78 кадров/с без окна); Linux, Python 3.13.5; один фактический замер в среде подготовки, не замер на ПК студента.

## Тесты
`python -m pytest -q`

## Автор
Указать ФИО и группу.

## Статус
Стартовый набор и публичные тесты отсутствуют. Проверки mypy/ruff и оконный режим не подтверждены. GitHub оформляется отдельно.
