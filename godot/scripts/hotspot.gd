@tool
class_name Hotspot
extends ReferenceRect
## Кликабельная область. Рамка видна только в редакторе: её можно двигать мышкой.

## Имя действия, его разбирает lobby.gd.
@export var action := ""
## Где Клейпин встаёт, чтобы взаимодействовать.
@export var stand_x := 0.0
## Куда он при этом смотрит: 1 вправо, -1 влево.
@export var look := 1
