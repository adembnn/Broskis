#!/bin/bash
# usage: run.sh <style letter> <workdir>   (renders one direction headless, 180 s max)
cd "$(dirname "$0")"
timeout 180 "/c/Program Files/Blender Foundation/Blender 5.0/blender.exe" -b -P pan_$1.py -- "$2" 2>&1 | grep -E "DONE|Error|Traceback|line " 
