# 프레임 문자 격자 출력 (손질 위치 찾기용): python3 dump.py idle 0 [y0 y1]
import sys
ns = {'__name__': 'x', '__file__': __file__.replace('dump.py', 'rig.py')}; exec(open('rig.py').read(), ns)
n, i = sys.argv[1], int(sys.argv[2]); y0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; y1 = int(sys.argv[4]) if len(sys.argv) > 4 else 47
cv = ns['render'](ns['ANIMS'][n][i])
if 'apply_patch' in ns: ns['apply_patch'](cv, n, i)
print('   ' + ''.join(str(x // 10) for x in range(48))); print('   ' + ''.join(str(x % 10) for x in range(48)))
for y in range(y0, y1): print('%2d %s' % (y, ''.join(cv.g[y])))
