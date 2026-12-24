# 내가 띄운 tour.py 만 끝내기
import psutil
for p in psutil.process_iter(['cmdline','cwd']):
    try:
        if 'scripts/tour.py' in (p.info['cmdline'] or []) and '일반판' in (p.info['cwd'] or ''): print('종료',p.pid); p.kill()
    except Exception: pass
