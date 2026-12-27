#!/usr/bin/env python3
"""Сверка картинок пинов, чтобы одна картинка не выходила в Pinterest дважды.

plan/pins_published.json — все картинки, которые уже вышли или стоят в Buffer
(sha256 файла -> путь и дата). Сравнивается сам файл, а не имя или заголовок.

  python3 plan/pin_check.py                  проверить весь запас bank.json
  python3 plan/pin_check.py ID [ID...]       проверить пины запаса по id
  python3 plan/pin_check.py --add ДАТА ID... записать пины как поставленные
                                             (до удаления их из bank.json)
Код выхода 1 — найден повтор. Запускать из любой папки, нужен только Python.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "plan" / "bank.json"
REG = ROOT / "plan" / "pins_published.json"


def image_path(pin):
    return pin["img"].split("/df-media/main/", 1)[1]


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main(args):
    pins = {p["id"]: p for p in json.loads(BANK.read_text(encoding="utf-8"))["pinterest"]}
    reg = json.loads(REG.read_text(encoding="utf-8"))
    date = None
    if args and args[0] == "--add":
        if len(args) < 3:
            sys.exit("Нужно: --add ДАТА ID...")
        date, args = args[1], args[2:]
    unknown = [i for i in args if i not in pins]
    if unknown:
        sys.exit("Нет в bank.json: " + ", ".join(unknown))

    bad, seen = False, {}
    for pid in args or pins:
        path = image_path(pins[pid])
        h = sha(path)
        if h in reg["images"]:
            bad = True
            print(f"ПОВТОР {pid}: картинка уже была {reg['images'][h]['date']} ({path})")
        elif h in seen:
            bad = True
            print(f"ПОВТОР {pid}: та же картинка в запасе у {seen[h]} ({path})")
        else:
            seen[h] = pid
            if date:
                reg["images"][h] = {"img": path, "date": date}
    if date:
        REG.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if not bad:
        print("Повторов нет")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
