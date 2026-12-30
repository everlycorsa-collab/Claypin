#!/bin/bash
# BLENDER=путь/к/blender.exe
exec "${BLENDER:-blender}" -b --factory-startup "$@"
