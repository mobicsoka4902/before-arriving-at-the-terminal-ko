import sys,json,glob,re,os,importlib.util
sys.path.insert(0,'/home/claude/baatt_ko/tools')
from config import *
def src(game=None):
    rows=[]
    for g in (['main','side'] if game is None else [game]):
        rows+=json.load(open(f'{W}/src/{g}.json'))
    return rows
def load_ko():
    """batch/*.py 의 KO 를 파일 이름 순서대로 합침 (뒤 파일이 이김). ⏎=줄바꿈, □=전각 공백(줄 앞 들여쓰기)으로 바꿔 읽음"""
    ko={}
    for p in sorted(glob.glob(f'{W}/batch/*.py')):
        spec=importlib.util.spec_from_file_location('b',p); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for k,v in m.KO.items(): ko[k]=v.replace('⏎','\r\n' if k.startswith('side/') else '\n').replace('□','\u3000')
    return ko
JP=re.compile('[぀-ヿ一-鿿０-９Ａ-ｚ]')
PREFIX=re.compile(r'^[\r\n　]*')
